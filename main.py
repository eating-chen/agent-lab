from llm import HelloAgentsLLM
from tools.registry import ToolExecutor
from tools.tools import get_current_time, search_calendar
from agent import ReActAgent
from native_agent import NativeReActAgent
from test_cases import TEST_CASES
from tools.schemas import GetCurrentTimeArgs, SearchCalendarArgs
from trajectory import save_trajectory
from datetime import datetime
from uuid import uuid4
from trajectory import (
    save_trajectory,
    normalize_react_trajectory,
    normalize_native_trajectory,
)

def main():
    # 1. Initialize LLM Client
    llm_client = HelloAgentsLLM()

    # 2. Initialize ToolExecutor
    tool_executor = ToolExecutor()

    # 3. Register tools
    tool_executor.register_tool(
        name="get_current_time",
        description="Get the current date and time. No input required.",
        func=get_current_time,
        schema=GetCurrentTimeArgs,
    )

    tool_executor.register_tool(
        name="search_calendar",
        description="Search calendar events by date (YYYY-MM-DD).",
        func=search_calendar,
        schema=SearchCalendarArgs,
    )


    agent = NativeReActAgent(
        llm_client=llm_client,
        tool_executor=tool_executor,
        max_steps=5,
    )
    agent_type = "native_react"
    

    # 4. Initialize ReAct Agent
    # agent = ReActAgent(
    #     llm_client=llm_client,
    #     tool_executor=tool_executor,
    #     max_steps=5,
    # )
    if agent_type == "native_react":
        agent = NativeReActAgent(
            llm_client=llm_client,
            tool_executor=tool_executor,
            max_steps=5,
        )
        normalize = normalize_native_trajectory

    elif agent_type == "text_react":
        agent = ReActAgent(
            llm_client=llm_client,
            tool_executor=tool_executor,
            max_steps=5,
        )
        normalize = normalize_react_trajectory

    else:
        raise ValueError(f"Unknown agent type: {agent_type}")

    # 5. Run Agent
    for case in [TEST_CASES[2]]:
        print(f"\n{'=' * 50}")
        print(f"Case ID: {case['id']}")
        print(f"Question: {case['question']}")
        print(f"Expected Tools: {case['expected_tools']}")

        answer = None

        try:
            answer = agent.run(case["question"])

        finally:
            raw_trajectory = agent.trajectory
            normalization_error = None

            try:
                trajectory = normalize(raw_trajectory)
            except (ValueError, TypeError, KeyError) as e:
                trajectory = None
                normalization_error = str(e)

            record = {
                "run_id": str(uuid4()),
                "timestamp": datetime.now().astimezone().isoformat(),
                "case_id": case["id"],
                "agent_type": agent_type,
                "model": llm_client.model,
                "question": case["question"],
                "expected_tools": case["expected_tools"],
                "tools": tool_executor.get_tool_definitions(),
                "raw_trajectory": raw_trajectory,
                "trajectory": trajectory,
                "final_answer": answer,
                "finished": answer is not None,
                "total_steps": (
                    len(trajectory)
                    if trajectory is not None else None
                ),
                "total_tool_calls": (
                    sum(len(step["tool_calls"]) for step in trajectory)
                    if trajectory is not None else None
                ),
                "normalization_error": normalization_error,
            }

            save_trajectory(
                record,
                file_path=f"data/{agent_type}_trajectories.jsonl",
            )

            print("💾 Trajectory saved!")

        print(f"Final Answer: {answer}")


if __name__ == "__main__":
    main()