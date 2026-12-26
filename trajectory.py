import json
from pathlib import Path
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class ToolCallRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    arguments: dict[str, Any]
    observation: Any

class TrajectoryStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step: int
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    content: str | None = None

def normalize_native_trajectory(
    messages: list[dict],
) -> list[dict]:

    normalized = []
    tool_results = {}

    # 1. Collect tool results
    for message in messages:
        if message["role"] == "tool":
            content = message["content"]

            try:
                content = json.loads(content)
            except json.JSONDecodeError:
                pass

            tool_results[message["tool_call_id"]] = content

    # 2. Process assistant messages
    for message in messages:
        if message["role"] != "assistant":
            continue

        tool_calls = []

        # 3. Process each tool call
        for tool_call in message.get("tool_calls") or []:
            observation = tool_results.get(tool_call["id"])

            tool_record = ToolCallRecord(
                name=tool_call["function"]["name"],
                arguments=json.loads(
                    tool_call["function"]["arguments"]
                ),
                observation=observation,
            )

            tool_calls.append(tool_record)

        # 4. Create TrajectoryStep
        step_record = TrajectoryStep(
            step=len(normalized) + 1,
            tool_calls=tool_calls,
            content=message.get("content") or None,
        )

        # 5. Append normalized step
        normalized.append(step_record.model_dump(mode="json"))

    return normalized


def normalize_react_trajectory(
    trajectory: list[dict],
) -> list[dict]:
    normalized = []

    for record in trajectory:
        step = record["step"]
        tool_name = record["tool_name"]
        tool_input = record["tool_input"]
        observation = record["observation"]

        # 1. Handle Finish
        if tool_name == "Finish":
            step_record = TrajectoryStep(
                step=step,
                content=tool_input,
            )

        else:
            # 2. Handle tool arguments
            if tool_name == "get_current_time" and tool_input == "":
                arguments = {}

            elif tool_name == "search_calendar":
                arguments = {"date": tool_input}

            else:
                raise ValueError(
                    f"Unexpected tool or input: {tool_name}[{tool_input}]"
                )

            # 3. Create ToolCallRecord
            tool_call = ToolCallRecord(
                name=tool_name,
                arguments=arguments,
                observation=observation,
            )

            # 4. Create TrajectoryStep
            step_record = TrajectoryStep(
                step=step,
                tool_calls=[tool_call],
            )

        # 5. Append normalized step
        normalized.append(step_record.model_dump(mode="json"))

    return normalized

def save_trajectory(
    record: dict,
    file_path: str = "data/trajectories.jsonl",
):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )