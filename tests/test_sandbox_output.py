from io import BytesIO

from sandbox_output import read_limited_output


def test_normal_output():

    stream = BytesIO(b"Hello World")

    output, truncated = read_limited_output(stream, 100)

    assert output == "Hello World"
    assert truncated is False


def test_large_output():

    stream = BytesIO(b"A" * 20000)

    output, truncated = read_limited_output(stream, 10000)

    assert truncated is True

    assert output == ("A" * 10000 + "\n[Output truncated]")


def test_empty_output():

    stream = BytesIO(b"")

    output, truncated = read_limited_output(stream, 100)

    assert output == ""
    assert truncated is False


def test_exact_limit():

    stream = BytesIO(b"A" * 100)

    output, truncated = read_limited_output(stream, 100)

    assert output == "A" * 100
    assert truncated is False


def test_invalid_utf8():

    stream = BytesIO(b"\xff\xfe")

    output, truncated = read_limited_output(stream, 100)

    assert isinstance(output, str)
    assert truncated is False
