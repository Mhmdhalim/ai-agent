from typing import BinaryIO


def read_limited_output(stream: BinaryIO, max_bytes: int) -> tuple[str, bool]:

    output = bytearray()
    truncated = False

    while chunk := stream.read(4096):
        remaining = max_bytes - len(output)

        if remaining > 0:
            output.extend(chunk[:remaining])

        if len(chunk) > remaining:
            truncated = True

    text = output.decode("utf-8", errors="replace")

    if truncated:
        text += "\n[Output truncated]"

    return text, truncated
