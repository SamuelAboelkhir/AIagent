import os
import subprocess

from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try:
        abs_path = os.path.abspath(working_directory)
        full_path = os.path.join(abs_path, file_path)
        norm_path = os.path.normpath(full_path)
        valid_path = os.path.commonpath([abs_path, norm_path]) == abs_path
        if not valid_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(os.path.abspath(norm_path)):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not os.path.abspath(norm_path).endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", norm_path]
        if args:
            command.extend(args)

        completed_process = subprocess.run(
            command, text=True, timeout=30, capture_output=True, cwd=abs_path
        )
        output_string = ""
        if completed_process.returncode != 0:
            output_string = f"Process exited with code {completed_process.returncode}"
        if not completed_process.stdout and not completed_process.stderr:
            output_string += "No output produced"
        if completed_process.stdout:
            output_string += f"STDOUT: {completed_process.stdout}"
        if completed_process.stderr:
            output_string += f"STDERR: {completed_process.stderr}"

        return output_string
    except Exception as e:
        return f"Error: executing Python file: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes/runs a python script",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to run, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="The arguments to the parameters of the function that will be ran",
            ),
        },
    ),
)
