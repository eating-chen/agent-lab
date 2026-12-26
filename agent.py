from config import BASE_SYSTEM_PROMPT, REACT_PROMPT_TEMPLATE
from llm import HelloAgentsLLM
from tools.registry import ToolExecutor
import re, json

class ReActAgent:
    """
    ReAct Agent class
    """
    def __init__(self, llm_client: HelloAgentsLLM, tool_executor: ToolExecutor, max_steps: int = 5):
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history = []
        self.trajectory = []

    def run(self, question: str):
        """
        Run the ReAct agent with a given question.
        """
        self.history = []
        current_step = 0
        self.trajectory = []
        while current_step < self.max_steps:
            current_step += 1
            print(f"--- 第 {current_step} 步 ---")

            tools_desc = self.tool_executor.get_available_tools()
            history_str = "\n".join(self.history)
            prompt = REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                question=question,
                history=history_str
            )

            messages = [
                {"role": "system", "content": BASE_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
            response_text = self.llm_client.think(messages=messages)
            step_record = {
                "step": current_step,
                "messages": messages,
                "raw_response": response_text,
                "thought": None,
                "action": None,
                "tool_name": None,
                "tool_input": None,
                "observation": None,
            }

            self.trajectory.append(step_record)

            if not response_text:
                print("error: LLM did not return a response.")
                break

            thought, action = self._parse_output(response_text)
            step_record["thought"] = thought
            step_record["action"] = action
            if thought:
                print(f"思考: {thought}")

            if not action:
                print("error: Invalid action format.")
                break

            # 4. 執行 Action
            tool_name, tool_input = self._parse_action(action)
            step_record["tool_name"] = tool_name
            step_record["tool_input"] = tool_input
            if tool_name is None or tool_input is None:
                print("error: Invalid tool format.")
                continue

            if tool_name == "Finish":
                return tool_input

            print(f"🎬 action: {tool_name}[{tool_input}]")
            
            tool_function = self.tool_executor.get_tool(tool_name)
            if not tool_function:
                observation = f"error: Tool '{tool_name}' not found."
            else:
                try:
                    if tool_input.strip() == "":
                        observation = tool_function()
                    else:
                        observation = tool_function(tool_input)

                except Exception as e:
                    observation = f"error: {type(e).__name__}: {e}"
                print(f"👀 observation: {observation}")

            step_record["observation"] = observation

            if isinstance(observation, (dict, list)):
                observation = json.dumps(
                    observation,
                    ensure_ascii=False,
                )
            if thought:
                self.history.append(f"Thought: {thought}")
            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")


        print("已達到最大步數，流程終止。")
        return None

    def _parse_output(self, text: str):
        """
        解析LLM的输出，提取Thought和Action。
        """
        # Thought: 匹配到 Action: 或文本末尾
        thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction:|$)", text, re.DOTALL)
        # Action: 匹配到文本末尾
        action_match = re.search(
            r"^[ \t]*Action:[ \t]*(.*?)(?=^[ \t]*(?:Thought|Action|Observation):|\Z)",
            text,
            re.MULTILINE | re.DOTALL,
        )
        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    def _parse_action(self, action_text: str):
        """
        解析 Action 字段，提取工具名稱和輸入。
        """
        match = re.fullmatch(
            r"(\w+)\[(.*)\]",
            action_text.strip(),
            re.DOTALL
        )
        if match:
            return match.group(1), match.group(2).strip()
        return None, None


