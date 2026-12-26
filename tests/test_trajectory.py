"""Step 7.5 — replay fixed messages without Ollama or production data."""

import json
from pathlib import Path

import pytest

from trajectory import (
    normalize_native_trajectory,
    normalize_react_trajectory,
    save_trajectory,
)

NOW = "2026-11-27T17:00:00+08:00"
DATE = "2026-11-28"
EVENTS = {
    "status": "success",
    "date": DATE,
    "events": [
        {"title": "English Reading", "start": "10:00", "end": "11:00"},
        {"title": "LeetCode", "start": "14:00", "end": "15:00"},
    ],
    "total_events": 2,
}
ANSWER = "明天有 English Reading 和 LeetCode。"


def tool_call(call_id: str, name: str, arguments: dict) -> dict:
    return {
        "id": call_id,
        "type": "function",
        "function": {"name": name, "arguments": json.dumps(arguments)},
    }


@pytest.fixture
def native_messages() -> list[dict]:
    """Case 003 with shortened prompt and final answer."""
    return [
        {"role": "system", "content": "Calendar assistant"},
        {"role": "user", "content": "我明天有哪些行程？"},
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [tool_call("clock", "get_current_time", {})],
        },
        {"role": "tool", "tool_call_id": "clock", "content": NOW},
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [tool_call("calendar", "search_calendar", {"date": DATE})],
        },
        {"role": "tool", "tool_call_id": "calendar", "content": json.dumps(EVENTS)},
        {"role": "assistant", "content": ANSWER},
    ]


def test_case_003_steps_and_arguments(native_messages):
    steps = normalize_native_trajectory(native_messages)

    assert [step["step"] for step in steps] == [1, 2, 3]
    assert sum(len(step["tool_calls"]) for step in steps) == 2
    assert steps[0]["tool_calls"][0]["observation"] == NOW
    assert steps[1]["tool_calls"] == [
        {"name": "search_calendar", "arguments": {"date": DATE}, "observation": EVENTS}
    ]
    assert steps[2] == {"step": 3, "tool_calls": [], "content": ANSWER}


def test_react_and_native_produce_same_steps(native_messages):
    react = [
        {
            "step": 1, "tool_name": "get_current_time",
            "tool_input": "", "observation": NOW,
        },
        {
            "step": 2, "tool_name": "search_calendar",
            "tool_input": DATE, "observation": EVENTS,
        },
        {
            "step": 3, "tool_name": "Finish",
            "tool_input": ANSWER, "observation": None,
        },
    ]
    assert normalize_react_trajectory(react) == normalize_native_trajectory(native_messages)


def test_two_results_in_reverse_order():
    calls = [
        tool_call("a", "search_calendar", {"date": DATE}),
        tool_call("b", "search_calendar", {"date": "2026-12-01"}),
    ]
    messages = [
        {"role": "assistant", "tool_calls": calls},
        {"role": "tool", "tool_call_id": "b", "content": '{"events": []}'},
        {"role": "tool", "tool_call_id": "a", "content": json.dumps(EVENTS)},
    ]
    steps = normalize_native_trajectory(messages)

    assert len(steps) == 1
    assert steps[0]["tool_calls"][0]["observation"] == EVENTS
    assert steps[0]["tool_calls"][1]["observation"] == {"events": []}


def test_answer_without_tool_calls():
    messages = [{"role": "assistant", "tool_calls": None, "content": "你好！"}]
    assert normalize_native_trajectory(messages) == [
        {"step": 1, "tool_calls": [], "content": "你好！"}
    ]


def test_save_trajectory_appends_jsonl(tmp_path: Path, native_messages):
    path = tmp_path / "data" / "runs.jsonl"
    record = {
        "case_id": "003",
        "raw_trajectory": native_messages,
        "trajectory": normalize_native_trajectory(native_messages),
        "final_answer": ANSWER,
    }
    first = {**record, "run_id": "run1"}
    second = {**record, "run_id": "run2"}

    save_trajectory(first, file_path=str(path))
    save_trajectory(second, file_path=str(path))

    lines = path.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line) for line in lines] == [first, second]
