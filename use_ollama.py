import json
from argparse import Namespace

import requests
from google.genai import types

from utils import TOOL_PROMPT, call_function, system_prompt


def use_ollama(messages: list[types.Content], args: Namespace):
    def generate_with_ollama(messages: list[types.Content]) -> str:
        formatted_messages = [
            {"role": "system", "content": system_prompt + "\n" + TOOL_PROMPT}
        ]

        for msg in messages:
            if msg.parts:
                content_text = "".join([part.text for part in msg.parts if part.text])
                if msg.role:
                    formatted_messages.append(
                        {"role": msg.role, "content": content_text}
                    )

        r = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "hf.co/unsloth/Qwen3-4B-GGUF:Q4_K_M",
                "messages": formatted_messages,
                "stream": False,
            },
            timeout=60,
        )
        r.raise_for_status()
        return r.json()["message"]["content"]

    def extract_json_object(s: str) -> dict:
        start = s.find("{")
        if start == -1:
            raise ValueError(f"Ollama did not return JSON: {s!r}")

        decoder = json.JSONDecoder()
        obj, _end = decoder.raw_decode(s[start:])
        return obj

    ollama_text = generate_with_ollama(messages)
    tool_call = extract_json_object(ollama_text)
    fc = types.FunctionCall(
        name=tool_call.get("name"), args=tool_call.get("args") or {}
    )
    result = call_function(fc, verbose=args.verbose)
    if (
        not result.parts
        or not result.parts[0].function_response
        or result.parts[0].function_response.response is None
    ):
        raise RuntimeError("Empty function response")
    return result.parts[0].function_response.response
