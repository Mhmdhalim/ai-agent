import pytest

from permissions import request_approval


@pytest.fixture
def args():
    return {"file_path": "hello.txt", "content": "Hello World"}


@pytest.mark.parametrize(
    "user_input, expected",
    [
        ("y", True),
        ("Y", True),
        ("  y  ", True),
        ("n", False),
        ("N", False),
        ("hello", False),
        ("", False),
    ],
)
def test_request_approval(monkeypatch, args, user_input, expected):

    monkeypatch.setattr("builtins.input", lambda _: user_input)

    result = request_approval("write_file", args)

    assert result == expected
