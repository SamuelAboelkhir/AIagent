import argparse
import os

from dotenv import load_dotenv
from google.genai import types

from use_gemini import use_gemini
from use_ollama import use_ollama
from utils import call_function


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="LLM prompt")
    parser.add_argument(
        "user_prompt",
        type=str,
        help="Your prompt (a string) that will be passed to the LLM",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    parser.add_argument(
        "-m",
        "--model",
        help="Selects a model",
    )

    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    provider = os.environ.get("LLM_PROVIDER", "gemini").lower()

    if args.model == "ollama":
        for _ in range(20):
            response = use_ollama(messages, args)

            if response.message.content:
                message = response.message
                messages.append(
                    types.Content(
                        role=message.role, parts=[types.Part(text=message.content)]
                    )
                )
                # print("messages so far: ", response.message)

            # print(response)
            function_results = []
            if response.message.tool_calls:
                for call in response.message.tool_calls:
                    fc = types.FunctionCall(
                        name=call.function.name,
                        args=dict(call.function.arguments),
                    )
                    function_call_result = call_function(fc, verbose=True)
                    if (
                        not function_call_result.parts
                        or not function_call_result.parts[0].function_response
                        or function_call_result.parts[0].function_response.response
                        is None
                    ):
                        raise RuntimeError("Empty function response")
                    if args.verbose:
                        print(
                            f"-> {function_call_result.parts[0].function_response.response}"
                        )
                    function_results.append(function_call_result.parts[0])
                    messages.append(
                        types.Content(role="assistent", parts=function_results)
                    )
            else:
                print(response.message.content)
                return response.message.content

    if args.model == "gemini":
        for _ in range(20):
            response = use_gemini(messages, args)

            if response.candidates:
                for candidate in response.candidates:
                    if candidate.content:
                        messages.append(candidate.content)

            if response.usage_metadata == None:
                raise RuntimeError("API call failed")

            if args.verbose:
                print(
                    f"User prompt: {args.user_prompt}\nPrompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}"
                )
            function_results = []
            if response.function_calls:
                for function_call in response.function_calls:
                    function_call_result = call_function(function_call=function_call)
                    if (
                        not function_call_result.parts
                        or not function_call_result.parts[0].function_response
                        or not function_call_result.parts[0].function_response.response
                    ):
                        raise RuntimeError(
                            f"Empty function response for {function_call.name}"
                        )
                    if args.verbose:
                        print(
                            f"-> {function_call_result.parts[0].function_response.response}"
                        )
                    function_results.append(function_call_result.parts[0])
                    messages.append(types.Content(role="user", parts=function_results))
            else:
                print(response.text)
                return response.text

    print("Maximum iterations reached without a final answer")
    exit(1)


if __name__ == "__main__":
    main()
