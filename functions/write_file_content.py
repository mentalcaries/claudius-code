import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites a file with the provided content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Name of file to be written to",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to be added to file",
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    absolute_path = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(absolute_path, file_path))
    valid_target_file = (
        os.path.commonpath([absolute_path, target_file]) == absolute_path
    )
    if not valid_target_file:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    if os.path.isdir(target_file):
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    os.makedirs(absolute_path, exist_ok=True)
    with open(target_file, "w") as f:
        try:
            if f.write(content):
                return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        except Exception:
            return f'Error: Unable to write file: "{file_path}"'
