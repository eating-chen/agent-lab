import json
from config import BASE_SYSTEM_PROMPT
from llm import HelloAgentsLLM
from tools.registry import ToolExecutor


class NativeReActAgent:
    def __init__(
        self,
        llm_client: HelloAgentsLLM,
        tool_executor: ToolExecutor,
        max_steps: int = 5,
    ):
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.trajectory: list[dict] = []

    def run(self, question: str) -> str:
        messages = [
            {"role": "system", "content": BASE_SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ]
        self.trajectory = messages

        tools = self.tool_executor.get_tool_definitions()

        for step in range(self.max_steps):
            print(f"\n--- Step {step + 1} ---")
            response = self.llm_client.chat(
                messages=messages,
                tools=tools,
            )

            messages.append(response.model_dump(
                include={"role", "content", "tool_calls"}, exclude_none=True))

            if not response.tool_calls:
                return response.content or ""

            for tool_call in response.tool_calls:
                name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)
                print(f"🔧 Tool: {name}")
                print(f"📥 Arguments: {arguments}")
                result = self.tool_executor.execute_tool(name, arguments)
                print(f"📤 Result: {result}")
                content = (
                    result
                    if isinstance(result, str)
                    else json.dumps(result, ensure_ascii=False)
                )
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": content,
                })



        raise RuntimeError("Maximum steps reached.")