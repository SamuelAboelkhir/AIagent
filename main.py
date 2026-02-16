import argparse
import os

from dotenv import load_dotenv
from google.genai import types

from use_gemini import use_gemini
from use_ollama import use_ollama

# def generate_with_ollama(messages: list[types.Content]) -> str:
#     formatted_messages = [
#         {"role": "system", "content": system_prompt + "\n" + TOOL_PROMPT}
#     ]
#
#     for msg in messages:
#         if msg.parts:
#             content_text = "".join([part.text for part in msg.parts if part.text])
#             if msg.role:
#                 formatted_messages.append({"role": msg.role, "content": content_text})
#
#     r = requests.post(
#         "http://localhost:11434/api/chat",
#         json={
#             "model": "hf.co/unsloth/Qwen3-4B-GGUF:Q4_K_M",
#             "messages": formatted_messages,
#             "stream": False,
#         },
#         timeout=60,
#     )
#     r.raise_for_status()
#     return r.json()["message"]["content"]
#
#
# def extract_json_object(s: str) -> dict:
#     m = re.search(r"\{.*\}", s, flags=re.DOTALL)
#     if not m:
#         raise ValueError(f"Ollama did not return JSON: {s!r}")
#     return json.loads(m.group(0))


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="LLM prompt")
    parser.add_argument(
        "user_prompt",
        type=str,
        help="Your prompt (a string) that will be passed to the LLM",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    provider = os.environ.get("LLM_PROVIDER", "gemini").lower()

    if provider == "ollama":
        print(use_ollama(messages, args))
    #     ollama_text = generate_with_ollama(messages)
    #     tool_call = extract_json_object(ollama_text)
    #     fc = types.FunctionCall(
    #         name=tool_call.get("name"), args=tool_call.get("args") or {}
    #     )
    #     result = call_function(fc, verbose=args.verbose)
    #     if (
    #         not result.parts
    #         or not result.parts[0].function_response
    #         or result.parts[0].function_response.response is None
    #     ):
    #         raise RuntimeError("Empty function response")
    #     print(result.parts[0].function_response.response)
    #     return
    #
    print(use_gemini(messages, args))
    # api_key = os.environ.get("GEMINI_API_KEY")
    # if api_key == None:
    #     raise RuntimeError("API key was not found")
    #
    # client = genai.Client(api_key=api_key)
    #
    # max_retries = 6
    # backoff = 5  # seconds
    #
    # response = None
    # for attempt in range(max_retries):
    #     try:
    #         response = client.models.generate_content(
    #             model=gemini_model,
    #             contents=messages,
    #             config=types.GenerateContentConfig(
    #                 system_instruction=system_prompt,
    #                 temperature=0,
    #                 tools=[available_functions],
    #             ),
    #         )
    #         break  # success
    #     except errors.ClientError as e:
    #         msg = str(e)
    #         is_429 = "429" in msg or "RESOURCE_EXHAUSTED" in msg
    #         if (not is_429) or attempt == max_retries - 1:
    #             raise
    #         # if API provided a retry delay, honor it; otherwise exponential-ish backoff
    #         retry_after = None
    #         try:
    #             retry_after = e.details[0].get(
    #                 "retryDelay"
    #             )  # might not exist / vary by version
    #         except Exception:
    #             pass
    #
    #         if isinstance(retry_after, str) and retry_after.endswith("s"):
    #             sleep_s = float(retry_after[:-1])
    #         else:
    #             sleep_s = backoff * (attempt + 1)
    #
    #         time.sleep(sleep_s)
    #
    # if response is None:
    #     raise RuntimeError("Gemini API call failed after retries")
    #
    # if response.usage_metadata == None:
    #     raise RuntimeError("API call failed")
    #
    # if args.verbose:
    #     print(
    #         f"User prompt: {args.user_prompt}\nPrompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}"
    #     )
    # function_results = []
    # if response.function_calls:
    #     for function_call in response.function_calls:
    #         function_call_result = call_function(function_call=function_call)
    #         if not function_call_result.parts:
    #             raise Exception("Function call response is empty")
    #         if not function_call_result.parts[0].function_response:
    #             raise Exception("Function response is None")
    #         if not function_call_result.parts[0].function_response.response:
    #             raise Exception("Actual function response is None")
    #         function_results.append(function_call_result.parts[0])
    #         if args.verbose:
    #             print(f"-> {function_call_result.parts[0].function_response.response}")
    # else:
    #     print(response.text)


if __name__ == "__main__":
    main()
