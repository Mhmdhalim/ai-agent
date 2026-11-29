import logging
from unittest.mock import MagicMock, call

import pytest

from main import generate_response

# ========================================
# Helper Functions
# ========================================


def create_tool_call(tool_id, name, arguments):

    tool_call = MagicMock()

    tool_call.id = tool_id
    tool_call.function.name = name
    tool_call.function.arguments = arguments

    return tool_call


def create_response(content=None, tool_calls=None, usage=None):

    response = MagicMock()
    response.usage = usage

    message = response.choices[0].message

    message.content = content
    message.tool_calls = tool_calls

    message.model_dump.return_value = {
        "role": "assistant",
        "content": content,
        "tool_calls": [
            {
                "id": tool.id,
                "type": "function",
                "function": {
                    "name": tool.function.name,
                    "arguments": tool.function.arguments,
                },
            }
            for tool in (tool_calls or [])
        ],
    }

    return response


# ========================================
# Fixtures
# ========================================


@pytest.fixture
def client():
    return MagicMock()


@pytest.fixture
def messages():
    return [
        {"role": "system", "content": "You are a coding assistant."},
        {"role": "user", "content": "Analyze the project."},
    ]


@pytest.fixture
def mock_dispatcher(monkeypatch):

    dispatcher = MagicMock()

    monkeypatch.setattr("main.call_function", dispatcher)

    return dispatcher


# ========================================
# Test 1: Normal Response
# ========================================


def test_normal_response(client, messages):

    response = create_response(content="Hello World")

    client.chat.completions.create.return_value = response

    result = generate_response(client, messages)

    assert result == "Hello World"

    client.chat.completions.create.assert_called_once()

    assert len(messages) == 2


# ========================================
# Test 2: Single Tool Call
# ========================================


def test_single_tool_call(client, messages, mock_dispatcher):

    tool = create_tool_call("call_001", "get_file_content", '{"file_path": "main.py"}')

    response_1 = create_response(tool_calls=[tool])

    response_2 = create_response(content="The file prints Hello.")

    client.chat.completions.create.side_effect = [response_1, response_2]

    mock_dispatcher.return_value = "print('Hello')"

    result = generate_response(client, messages)

    assert result == "The file prints Hello."

    assert client.chat.completions.create.call_count == 2

    mock_dispatcher.assert_called_once_with(
        "get_file_content", '{"file_path": "main.py"}'
    )

    assert len(messages) == 4

    assert messages[-1] == {
        "role": "tool",
        "tool_call_id": "call_001",
        "content": "print('Hello')",
    }


# ========================================
# Test 3: Multiple Tool Calls
# ========================================


def test_multiple_tool_calls(client, messages, mock_dispatcher):

    tool_1 = create_tool_call("call_001", "get_files_info", "{}")

    tool_2 = create_tool_call(
        "call_002", "get_file_content", '{"file_path": "main.py"}'
    )

    response_1 = create_response(tool_calls=[tool_1, tool_2])

    response_2 = create_response(content="Analysis completed.")

    client.chat.completions.create.side_effect = [response_1, response_2]

    mock_dispatcher.side_effect = ["main.py", "print('Hello')"]

    result = generate_response(client, messages)

    assert result == "Analysis completed."

    assert client.chat.completions.create.call_count == 2

    assert mock_dispatcher.call_count == 2

    mock_dispatcher.assert_has_calls(
        [
            call("get_files_info", "{}"),
            call("get_file_content", '{"file_path": "main.py"}'),
        ]
    )

    assert len(messages) == 5

    assert messages[-2]["tool_call_id"] == "call_001"
    assert messages[-1]["tool_call_id"] == "call_002"


# ========================================
# Test 4: Multiple Iterations
# ========================================


def test_multiple_iterations(client, messages, mock_dispatcher):

    tool_1 = create_tool_call("call_001", "get_files_info", "{}")

    tool_2 = create_tool_call(
        "call_002", "get_file_content", '{"file_path": "main.py"}'
    )

    response_1 = create_response(tool_calls=[tool_1])

    response_2 = create_response(tool_calls=[tool_2])

    response_3 = create_response(content="Project analyzed successfully.")

    client.chat.completions.create.side_effect = [response_1, response_2, response_3]

    mock_dispatcher.side_effect = ["main.py", "print('Hello')"]

    result = generate_response(client, messages)

    assert result == "Project analyzed successfully."

    assert client.chat.completions.create.call_count == 3

    assert mock_dispatcher.call_count == 2

    assert len(messages) == 6


# ========================================
# Test 5: Maximum Iterations
# ========================================


def test_max_iterations(client, messages, mock_dispatcher, monkeypatch):

    monkeypatch.setattr("main.MAX_TOOL_CALLS", 30)

    tool_1 = create_tool_call("call_001", "get_files_info", "{}")

    tool_2 = create_tool_call("call_002", "get_files_info", "{}")

    client.chat.completions.create.side_effect = [
        create_response(tool_calls=[tool_1]),
        create_response(tool_calls=[tool_2]),
    ]

    mock_dispatcher.return_value = "main.py"

    result = generate_response(client, messages, max_iterations=2)

    assert result == "Error: Maximum iterations reached."

    assert client.chat.completions.create.call_count == 2

    assert mock_dispatcher.call_count == 2


# ========================================
# Test 6: Maximum Tool Calls
# ========================================


def test_max_tool_calls(client, messages, mock_dispatcher, monkeypatch):

    monkeypatch.setattr("main.MAX_TOOL_CALLS", 1)

    tool_1 = create_tool_call("call_001", "get_files_info", "{}")

    tool_2 = create_tool_call(
        "call_002", "get_file_content", '{"file_path": "main.py"}'
    )

    response = create_response(tool_calls=[tool_1, tool_2])

    client.chat.completions.create.return_value = response

    mock_dispatcher.return_value = "main.py"

    result = generate_response(client, messages)

    assert result == "Error: Maximum tool calls reached."

    assert mock_dispatcher.call_count == 1

    assert client.chat.completions.create.call_count == 1

    assert len(messages) == 5

    assert messages[-2] == {
        "role": "tool",
        "tool_call_id": "call_001",
        "content": "main.py",
    }

    assert messages[-1] == {
        "role": "tool",
        "tool_call_id": "call_002",
        "content": "Error: Maximum tool calls reached.",
    }


# ========================================
# Test 7: Token Usage Tracking
# ========================================


def test_token_usage(client, messages, mock_dispatcher, caplog):

    usage_1 = MagicMock(prompt_tokens=100, completion_tokens=20)

    usage_2 = MagicMock(prompt_tokens=200, completion_tokens=50)

    tool = create_tool_call("call_001", "get_files_info", "{}")

    response_1 = create_response(tool_calls=[tool], usage=usage_1)

    response_2 = create_response(content="Done.", usage=usage_2)

    client.chat.completions.create.side_effect = [response_1, response_2]

    mock_dispatcher.return_value = "main.py"

    with caplog.at_level(logging.INFO):
        result = generate_response(client, messages)

    assert result == "Done."

    assert "Prompt tokens: 300" in caplog.text
    assert "Completion tokens: 70" in caplog.text
    assert "Total tokens: 370" in caplog.text
    assert "Total iterations: 2" in caplog.text
    assert "Total tool calls: 1" in caplog.text


# ========================================
# Test 8: Tool Execution Error
# ========================================


def test_tool_execution_error(client, messages, mock_dispatcher):

    tool = create_tool_call(
        "call_001", "get_file_content", '{"file_path": "missing.py"}'
    )

    response_1 = create_response(tool_calls=[tool])

    response_2 = create_response(content="The requested file does not exist.")

    client.chat.completions.create.side_effect = [response_1, response_2]

    mock_dispatcher.return_value = "Error: 'missing.py' is not a file."

    result = generate_response(client, messages)

    assert result == "The requested file does not exist."

    assert messages[-1]["role"] == "tool"

    assert messages[-1]["content"] == ("Error: 'missing.py' is not a file.")

    assert client.chat.completions.create.call_count == 2
