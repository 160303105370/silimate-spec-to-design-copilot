import ast
import json
import re
from typing import Any, Dict

from groq import Groq

from .config import get_env


def get_client() -> Groq:
    api_key = get_env("GROQ_API_KEY")
    return Groq(api_key=api_key)


def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    client = get_client()
    model_name = get_env("GROQ_MODEL")

    response = client.chat.completions.create(
        model=model_name,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    message_content = response.choices[0].message.content
    if isinstance(message_content, list):
        message = "".join(part.get("text", "") for part in message_content)
    else:
        message = message_content or ""

    return message.strip()


def _find_json_block(text: str) -> str:
    start_index = text.find("{")
    if start_index == -1:
        raise ValueError("No JSON object found in model output.")

    depth = 0
    for index, char in enumerate(text[start_index:], start=start_index):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start_index:index + 1]

    end_index = text.rfind("}")
    if end_index != -1:
        return text[start_index:end_index + 1]

    raise ValueError("Unable to isolate JSON object from model output.")


def _remove_json_comments(text: str) -> str:
    output = []
    in_string = False
    is_escaped = False
    index = 0

    while index < len(text):
        char = text[index]

        if in_string:
            output.append(char)
            if is_escaped:
                is_escaped = False
            elif char == "\\":
                is_escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue

        if char == '"':
            in_string = True
            output.append(char)
            index += 1
            continue

        if char == "/" and index + 1 < len(text):
            next_char = text[index + 1]
            if next_char == "/":
                index += 2
                while index < len(text) and text[index] not in "\r\n":
                    index += 1
                continue
            if next_char == "*":
                index += 2
                while index + 1 < len(text) and not (
                    text[index] == "*" and text[index + 1] == "/"
                ):
                    index += 1
                index += 2
                continue

        output.append(char)
        index += 1

    return "".join(output)


def _normalize_json_text(text: str) -> str:
    text = _remove_json_comments(text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r",\s*([}\]])", r"\1", text)
    text = re.sub(r"'(?P<inner>[^']*)'", r'"\g<inner>"', text)
    return text


def extract_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()

    json_block = _find_json_block(text)

    try:
        return json.loads(json_block)
    except json.JSONDecodeError as first_error:
        normalized = _normalize_json_text(json_block)
        try:
            return json.loads(normalized)
        except json.JSONDecodeError:
            try:
                python_value = ast.literal_eval(normalized)
                return json.loads(json.dumps(python_value))
            except Exception as second_error:
                raise ValueError(
                    f"Unable to parse JSON from model output. "
                    f"Original error: {first_error}. "
                    f"Fallback error: {second_error}. "
                    f"Raw output:\n{text}"
                )
