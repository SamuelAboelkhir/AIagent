import json
from argparse import Namespace

from google.genai import types
from ollama import chat

from utils import TOOL_PROMPT, system_prompt
from utils.call_function import available_functions_ollama


def extract_json_object(s: str) -> dict:
    start = s.find("{")
    if start == -1:
        return {"ValueError": f"Ollama did not return JSON: {s!r}"}
    decoder = json.JSONDecoder()
    obj, _end = decoder.raw_decode(s[start:])
    return obj


def use_ollama(messages: list[types.Content], args: Namespace):
    formatted_messages = [
        {"role": "system", "content": system_prompt + "\n" + TOOL_PROMPT}
    ]

    for msg in messages:
        parts_content = []
        if msg.parts:
            for part in msg.parts:
                if part.text:
                    parts_content.append(part.text)
                elif part.function_response:
                    result_str = json.dumps(part.function_response.response)
                    parts_content.append(result_str)

            content_text = "\n".join(parts_content)

            role = msg.role or ""
            if any(part.function_response for part in msg.parts):
                role = "tool"

            formatted_messages.append({"role": role, "content": content_text})

    response = chat(
        model="hf.co/unsloth/Qwen3-4B-GGUF:Q4_K_M",
        messages=formatted_messages,
        tools=available_functions_ollama,
    )

    return response
