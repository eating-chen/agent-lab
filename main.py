from llm import HelloAgentsLLM
from tools.registry import ToolExecutor
from tools.tools import get_current_time, search_calendar
from agent import ReActAgent
from test_cases import TEST_CASES
from tools.schemas import GetCurrentTimeArgs, SearchCalendarArgs
from trajectory import save_trajectory
from datetime import datetime
from uuid import uuid4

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

    # 4. Initialize ReAct Agent
    agent = ReActAgent(
        llm_client=llm_client,
        tool_executor=tool_executor,
        max_steps=5,
    )

    # 5. Run Agent
    for case in TEST_CASES:
        print(f"\n{'=' * 50}")
        print(f"Case ID: {case['id']}")
        print(f"Question: {case['question']}")
        print(f"Expected Tools: {case['expected_tools']}")

        answer = agent.run(case["question"])

        record = {
            "run_id": str(uuid4()),
            "timestamp": datetime.now().astimezone().isoformat(),
            "case_id": case["id"],
            "model": "qwen3:1.7b",
            "question": case["question"],
            "expected_tools": case["expected_tools"],
            "trajectory": agent.trajectory,
            "final_answer": answer,
            "finished": bool(
                agent.trajectory
                and agent.trajectory[-1]["tool_name"] == "Finish"
            ),
            "total_steps": len(agent.trajectory),
        }

        save_trajectory(record)

        print(f"Final Answer: {answer}")
        print("💾 Trajectory saved!")


if __name__ == "__main__":
    main()