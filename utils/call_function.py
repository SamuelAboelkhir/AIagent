from google.genai import types

from functions import (get_file_content, get_files_info, run_python_file,
                       schema_get_file_content, schema_get_files_info,
                       schema_run_python_file, schema_write_file, write_file)

available_functions = types.Tool(
    function_declarations=[
        schema_get_file_content,
        schema_get_files_info,
        schema_run_python_file,
        schema_write_file,
    ],
)

available_functions_ollama = [
    {
        "type": "function",
        "function": {
            "name": "get_file_content",
            "description": "Reads the content of the file at file_path if it exists",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to read, relative to the working directory (default is the working directory itself)",
                    }
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_files_info",
            "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_python_file",
            "description": "Executes/runs a python script",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to run, relative to the working directory (default is the working directory itself)",
                    },
                    "args": {
                        "type": "string",
                        "description": "The arguments to the parameters of the function that will be ran",
                    },
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Creates a file at the specified file_path with the provided contents, or, overwrites the file if it already exists",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the file to read, relative to the working directory (default is the working directory itself)",
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to be written in the file",
                    },
                },
                "required": ["file_path", "content"],
            },
        },
    },
]


def call_function(function_call: types.FunctionCall, verbose: bool = False):
    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file,
    }
    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    print(f" - Calling function: {function_call.name}")

    function_name = function_call.name or ""

    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    args = dict(function_call.args) if function_call.args else {}
    args["working_directory"] = "./calculator"
    function_result = function_map[function_name](**args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )
