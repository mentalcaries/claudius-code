import os
from config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the full text content of a specific file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path):
    absolute_path = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(absolute_path, file_path))
    valid_target_file = (
        os.path.commonpath([absolute_path, target_file]) == absolute_path
    )
    if not valid_target_file:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    file_exists = os.path.isfile(target_file)
    if not file_exists:
        return f'Error: File not found or is not a regular file: "{file_path}"'

    with open(target_file, "r") as f:
        try:
            content = f.read(MAX_CHARS)
            if f.read(1):
                print("File contents truncated")
                content += (
                    f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                )
            return content
        except Exception:
            return f'Error: Unable to read file: "{file_path}"'
