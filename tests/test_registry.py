from unittest.mock import Mock
import pytest
from pydantic import BaseModel, ConfigDict, ValidationError
from tools.registry import ToolExecutor


class DummySchema(BaseModel):
    model_config = ConfigDict(extra="forbid")
    x: int

class EmptySchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


@pytest.fixture
def tool_executor():
    return ToolExecutor()


def test_register_tool(tool_executor):
    def dummy_func(x: int):
        return x * 2

    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool for testing.",
        func=dummy_func,
        schema=DummySchema,
    )

    assert "dummy_tool" in tool_executor.tools
    tool_info = tool_executor.tools["dummy_tool"]
    assert tool_info["description"] == "A dummy tool for testing."
    assert tool_info["func"] == dummy_func
    assert tool_info["schema"] == DummySchema


def test_execute_tool_valid_args(tool_executor):

    dummy_func = Mock(side_effect=lambda x: x * 2)

    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool for testing.",
        func=dummy_func,
        schema=DummySchema,
    )

    result = tool_executor.execute_tool(
        "dummy_tool", {"x": 3}
    )

    assert result == 6
    dummy_func.assert_called_once_with(x=3)


def test_execute_tool_invalid_args(tool_executor):
    dummy_func = Mock()

    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool for testing.",
        func=dummy_func,
        schema=DummySchema,
    )

    with pytest.raises(ValidationError):
        tool_executor.execute_tool("dummy_tool", {})

    dummy_func.assert_not_called()


def test_execute_tool_invalid_type(tool_executor):
    dummy_func = Mock()

    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool for testing.",
        func=dummy_func,
        schema=DummySchema,
    )

    with pytest.raises(ValidationError):
        tool_executor.execute_tool(
            "dummy_tool", {"x": "hello"}
        )

    dummy_func.assert_not_called()


def test_execute_tool_extra_args(tool_executor):
    dummy_func = Mock()

    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool for testing.",
        func=dummy_func,
        schema=DummySchema,
    )

    with pytest.raises(ValidationError):
        tool_executor.execute_tool(
            "dummy_tool", {"x": 3, "y": 5}
        )

    dummy_func.assert_not_called()


def test_execute_unknown_tool(tool_executor):
    with pytest.raises(ValueError, match="Tool 'unknown_tool' not found"):
        tool_executor.execute_tool(
            "unknown_tool", {"x": 3}
        )


def test_execute_tool_no_args(tool_executor):
    # Arrange
    dummy_func = Mock(return_value="No args")

    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool for testing.",
        func=dummy_func,
        schema=EmptySchema,
    )

    result = tool_executor.execute_tool("dummy_tool", {})

    assert result == "No args"
    dummy_func.assert_called_once_with()


def test_get_tool_definitions(tool_executor):
    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool for testing.",
        func=Mock(),
        schema=DummySchema,
    )

    tool_definitions = tool_executor.get_tool_definitions()

    assert len(tool_definitions) == 1

    definition = tool_definitions[0]

    assert definition["type"] == "function"
    assert definition["function"]["name"] == "dummy_tool"
    assert definition["function"]["description"] == (
        "A dummy tool for testing."
    )

    parameters = definition["function"]["parameters"]

    assert parameters["type"] == "object"
    assert parameters["properties"]["x"]["type"] == "integer"
    assert parameters["required"] == ["x"]
    assert parameters["additionalProperties"] is False


def test_get_tool_definitions_no_args(tool_executor):
    tool_executor.register_tool(
        name="dummy_tool",
        description="A dummy tool without arguments.",
        func=Mock(),
        schema=EmptySchema,
    )

    tool_definitions = tool_executor.get_tool_definitions()

    assert len(tool_definitions) == 1

    definition = tool_definitions[0]

    assert definition["type"] == "function"
    assert definition["function"]["name"] == "dummy_tool"

    parameters = definition["function"]["parameters"]

    assert parameters["type"] == "object"
    assert parameters["properties"] == {}
    assert parameters["additionalProperties"] is False
    assert parameters.get("required", []) == []
