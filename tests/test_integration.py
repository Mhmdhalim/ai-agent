from unittest.mock import MagicMock

from main import generate_response


def test_agent_reads_real_file(tmp_path, monkeypatch):

    # Create a real temporary file
    file = tmp_path / "main.py"
    file.write_text("print('Hello World')", encoding="utf-8")

    monkeypatch.setattr("call_function.WORKING_DIRECTORY", tmp_path)

    client = MagicMock()

    # First API response
    response_1 = MagicMock()
    response_1.usage = None

    message_1 = response_1.choices[0].message

    tool = MagicMock()
    tool.id = "call_001"
    tool.function.name = "get_file_content"
    tool.function.arguments = '{"file_path": "main.py"}'

    message_1.content = None
    message_1.tool_calls = [tool]

    message_1.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [
            {
                "id": "call_001",
                "type": "function",
                "function": {
                    "name": "get_file_content",
                    "arguments": '{"file_path": "main.py"}',
                },
            }
        ],
    }

    # Second API response
    response_2 = MagicMock()
    response_2.usage = None

    response_2.choices[0].message.content = "The program prints Hello World."

    response_2.choices[0].message.tool_calls = None

    client.chat.completions.create.side_effect = [response_1, response_2]

    messages = [{"role": "user", "content": "Read main.py"}]

    result = generate_response(client, messages)

    assert result == "The program prints Hello World."

    assert client.chat.completions.create.call_count == 2

    assert messages[-1] == {
        "role": "tool",
        "tool_call_id": "call_001",
        "content": "print('Hello World')",
    }
