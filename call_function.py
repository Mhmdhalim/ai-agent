import json

from pydantic import ValidationError

from config import ALLOW_FILE_WRITING, WORKING_DIRECTORY
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file
from models import ARGUMENT_MODELS
from permissions import request_approval

FUNCTION_MAP = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}


def call_function(function_name: str, arguments: str) -> str:

    if function_name not in FUNCTION_MAP:
        return f"Error: Unknown function '{function_name}'."

    try:
        args = json.loads(arguments)

        if not isinstance(args, dict):
            return "Error: Arguments must be a dictionary."

        if "working_directory" in args:
            return "Error: Cannot override working directory."

        model = ARGUMENT_MODELS[function_name]

        validated_args = model.model_validate(args)

        args = validated_args.model_dump()

        if function_name == "write_file" and not ALLOW_FILE_WRITING:
            return "Error: File writing is disabled."

        if function_name == "run_python_file":
            return (
                "Error: Python execution is disabled until sandboxing is implemented."
            )

        if function_name == "write_file":
            if not request_approval(function_name, args):
                return "Error: Operation rejected by the user."

        function = FUNCTION_MAP[function_name]

        result = function(str(WORKING_DIRECTORY), **args)

        return result

    except json.JSONDecodeError:
        return "Error: Invalid JSON arguments."

    except ValidationError:
        return "Error: Invalid arguments."

    except TypeError as e:
        return f"Error: Invalid arguments: {e}"
