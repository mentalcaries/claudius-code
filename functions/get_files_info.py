import os
from google.genai import types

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

def list_contents(path, files):
    for element in files:
        file_path = os.path.join(path, element)
        file_size = None
        is_dir = False

        try:
            file_size = os.path.getsize(file_path)
            is_dir = os.path.isdir(file_path)

        except Exception:
            print(f" - Error: No access to  {element}")

        print(f" - {element}: file_size={file_size}, is_dir={is_dir}")


def get_files_info(working_directory, directory="."):
    absolute_path = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(absolute_path, directory))
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    directory_exists = os.path.isdir(target_dir)

    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    

    if not directory_exists:
        return f'Error: "{directory}" is not a directory'

    dir_contents = os.listdir(target_dir)
    print(f"Result for '{working_directory}' directory:")
    list_contents(target_dir, dir_contents)
