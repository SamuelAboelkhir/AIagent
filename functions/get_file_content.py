import os

from google.genai import types

from utils.config import MAX_CHARS


def get_file_content(working_directory, file_path):
    try:
        abs_path = os.path.abspath(working_directory)
        full_path = os.path.join(abs_path, file_path)
        norm_path = os.path.normpath(full_path)
        print(norm_path)
        valid_path = os.path.commonpath([abs_path, norm_path]) == abs_path
        if not valid_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working file_path'

        if not os.path.isfile(os.path.abspath(norm_path)):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(norm_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if f.read(1):
                file_content_string += (
                    f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                )
        return file_content_string
    except Exception as e:
        return f"Error: {e}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the content of the file at file_path if it exists",
    parameters=types.Schema(
        required=["file_path"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
