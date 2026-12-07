from typing import Dict, Any
from typing import Callable
from pydantic import BaseModel

class ToolExecutor:
    """
    tool executor class to manage and execute registered tools."""
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}


    def register_tool(self, name: str, description: str, func: Callable, schema: type[BaseModel]):
        """
        register a tool with its name, description, and execution function.
        """
        if name in self.tools:
            print(f"warning: tool '{name}' already exists and will be overwritten.")
        self.tools[name] = {"description": description, "func": func, "schema": schema}
        print(f"tool '{name}' has been registered.")

    def get_tool(self, name: str) -> Callable | None:
        """
        get the execution function of a tool by its name.
        """
        return self.tools.get(name, {}).get("func")

    def get_available_tools(self) -> str:
        """
        get the formatted description string of all available tools.
        """
        return "\n".join([
            f"- {name}: {info['description']}" 
            for name, info in self.tools.items()
        ])

    def execute_tool(self, name: str, arguments: dict):

        tool_info = self.tools.get(name)
        if not tool_info:
            raise ValueError(f"Tool '{name}' not found.")

        func = tool_info["func"]
        schema = tool_info["schema"]

        validated_args = schema.model_validate(arguments)

        validated_args_dict = validated_args.model_dump()

        return func(**validated_args_dict)

    def get_tool_definitions(self) -> list[dict]:

        func_definitions = []
        for name, info in self.tools.items():
            schema = info["schema"]
            description = info["description"]
            json_schema = schema.model_json_schema()
            func_definition = {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": json_schema
                }
            }
            func_definitions.append(func_definition)
        return func_definitions