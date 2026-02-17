import os
import time
from argparse import Namespace

from google import genai
from google.genai import errors, types

from utils import available_functions, gemini_model, system_prompt


def use_gemini(messages: list[types.Content], args: Namespace):
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("API key was not found")

    client = genai.Client(api_key=api_key)

    max_retries = 6
    backoff = 5  # seconds

    response = None
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=gemini_model,
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0,
                    tools=[available_functions],
                ),
            )
            break  # success
        except errors.ClientError as e:
            msg = str(e)
            is_429 = "429" in msg or "RESOURCE_EXHAUSTED" in msg
            if (not is_429) or attempt == max_retries - 1:
                raise
            # if API provided a retry delay, honor it; otherwise exponential-ish backoff
            retry_after = None
            try:
                retry_after = e.details[0].get(
                    "retryDelay"
                )  # might not exist / vary by version
            except Exception:
                pass

            if isinstance(retry_after, str) and retry_after.endswith("s"):
                sleep_s = float(retry_after[:-1])
            else:
                sleep_s = backoff * (attempt + 1)

            time.sleep(sleep_s)

    if response is None:
        raise RuntimeError("Gemini API call failed after retries")

    return response
