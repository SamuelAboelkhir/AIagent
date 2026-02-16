import os

from google.genai import types


def get_files_info(working_directory, directory="."):
    try:
        abs_path = os.path.abspath(working_directory)
        full_path = os.path.join(abs_path, directory)
        norm_path = os.path.normpath(full_path)
        valid_path = os.path.commonpath([abs_path, norm_path]) == abs_path
        if not valid_path:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(os.path.abspath(norm_path)):
            return f'Error: "{directory}" is not a directory'
        items_list = os.listdir(norm_path)
        items_info_list = []
        for item in items_list:
            item_path = os.path.join(norm_path, item)
            items_info_list.append(
                f"- {item}: file_size={os.path.getsize(item_path)} bytes, is_dir={os.path.isdir(item_path)}"
            )
        return "\n".join(items_info_list)
    except Exception as e:
        return f"Error: {e}"


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
