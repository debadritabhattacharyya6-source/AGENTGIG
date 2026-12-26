
import os
import json

from dotenv import load_dotenv
from ollama import Client

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")

OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://localhost:11434"
)

LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "120"))

client = Client(
    host=OLLAMA_HOST,
    timeout=LLM_TIMEOUT
)


# --------------------------------------------------
# SHARED LLM REQUEST
# --------------------------------------------------

def _generate(instructions: str, prompt: str, json_mode=False) -> str:
    """
    Common Ollama request handler.
    Supports both normal text and JSON responses.
    """

    if not instructions or not prompt:
        raise ValueError("Instructions and prompt cannot be empty.")

    try:
        request = {
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": instructions
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "options": {
                "temperature": 0.7
            }
        }

        if json_mode:
            request["format"] = "json"

        response = client.chat(**request)

        result = response.message.content

        if not isinstance(result, str) or not result.strip():
            raise RuntimeError("LLM response is empty.")

        return result.strip()

    except Exception as error:
        raise RuntimeError(
            f"Ollama request failed: {error}"
        ) from error


# --------------------------------------------------
# NORMAL TEXT RESPONSE
# --------------------------------------------------

def ask_llm(instructions: str, prompt: str) -> str:
    """
    Send a prompt to Ollama and return text.
    """

    return _generate(instructions, prompt)


# --------------------------------------------------
# JSON RESPONSE
# --------------------------------------------------

def ask_llm_json(instructions: str, prompt: str) -> dict:
    """
    Send a prompt to Ollama and return parsed JSON.
    """

    result = _generate(
        instructions,
        prompt,
        json_mode=True
    )

    try:
        parsed = json.loads(result)

        if not isinstance(parsed, dict):
            raise ValueError(
                "LLM JSON response must be an object."
            )

        return parsed

    except json.JSONDecodeError as error:
        raise ValueError(
            f"LLM returned invalid JSON: {result}"
        ) from error
