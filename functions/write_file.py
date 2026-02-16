import os

from google.genai import types


def write_file(working_directory, file_path, content):
    try:
        abs_path = os.path.abspath(working_directory)
        full_path = os.path.join(abs_path, file_path)
        norm_path = os.path.normpath(full_path)
        valid_path = os.path.commonpath([abs_path, norm_path]) == abs_path
        if not valid_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(os.path.abspath(norm_path)):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        parent_dirs = os.path.normpath(
            os.path.join(abs_path, os.path.dirname(file_path))
        )
        os.makedirs(name=parent_dirs, exist_ok=True)
        with open(norm_path, "w") as f:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Creates a file at the specified file_path with the provided contents, or, overwrites the file if it already exists",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to the file to be writen in, relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written in the file",
            ),
        },
    ),
)
