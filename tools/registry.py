from typing import Dict, Any

class ToolExecutor:
    """
    tool executor class to manage and execute registered tools."""
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}


    def register_tool(self, name: str, description: str, func: callable):
        """
        register a tool with its name, description, and execution function.
        """
        if name in self.tools:
            print(f"warning: tool '{name}' already exists and will be overwritten.")
        self.tools[name] = {"description": description, "func": func}
        print(f"tool '{name}' has been registered.")

    def get_tool(self, name: str) -> callable:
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
