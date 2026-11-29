from pydantic import BaseModel, ConfigDict


class ToolArguments(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class GetFilesInfoArgs(ToolArguments):
    directory: str = "."


class GetFileContentArgs(ToolArguments):
    file_path: str


class WriteFileArgs(ToolArguments):
    file_path: str
    content: str


class RunPythonFileArgs(ToolArguments):
    file_path: str
    args: list[str] | None = None


ARGUMENT_MODELS = {
    "get_files_info": GetFilesInfoArgs,
    "get_file_content": GetFileContentArgs,
    "write_file": WriteFileArgs,
    "run_python_file": RunPythonFileArgs,
}
