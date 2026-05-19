import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from call_function import available_functions
from functions.call_function import call_function


def generate_content(client, messages, is_verbose):
    print("Generating...")

    for _ in range(20):
        function_responses = []
        content = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ),
        )

        if not content.usage_metadata:
            raise RuntimeError("API request failed. Try again later")

        if content.candidates:
            for candidate in content.candidates:
                messages.append(candidate.content)

        if is_verbose:
            print(f"Prompt tokens: {content.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {content.usage_metadata.candidates_token_count}")

        if not content.function_calls:
            print("Final response:")
            print(content.text)
            return

        if content.function_calls:
            for function_call in content.function_calls:
                print(f"Calling function: {function_call.name}({function_call.args})")
                result = call_function(function_call, is_verbose)
                if (
                    not result.parts
                    or not result.parts[0].function_response
                    or not result.parts[0].function_response.response
                ):
                    raise RuntimeError(
                        f"Empty function response for {function_call.name}"
                    )
                if is_verbose:
                    print(f"-> {result.parts[0].function_response.response}")
                function_responses.append(result.parts[0])
        messages.append(types.Content(role="user", parts=function_responses))

    print("AI still isn't that good. Unable to generate useful response")
    exit(1)


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key == None:
        raise RuntimeError("Api key not found")
    client = genai.Client(api_key=api_key)

    user_prompt = args.user_prompt
    is_verbose = args.verbose
    if is_verbose:
        print(f"User prompt: {user_prompt}")

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    print("Claudius code agent running..")
    print("")
    generate_content(client, messages, is_verbose)


if __name__ == "__main__":
    main()
