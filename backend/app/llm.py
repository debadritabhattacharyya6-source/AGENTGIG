import os 
from dotenv import load_dotenv
import json
from ollama import Client

#load env variables
load_dotenv()

MODEL=os.getenv("OLLAMA_MODEL","qwen3.5:4b")
OLLAMA_HOST=os.getenv("OLLAMA_HOST",
    "http://localhost:11434")

client= Client(host=OLLAMA_HOST)

#ask_llm wrapper function
def ask_llm(instructions:str, prompt: str)-> str:
    """
    send a prompt to llm andreturn response
    """
    response= client.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": instructions
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={"temperature":0.7}
    )
    result=response.message.content.strip()
    if not result:
        raise RuntimeError("LLM response is empty.")

    return result

def ask_llm_json(instructions:str,prompt: str)-> dict:
    response=client.chat(
        model=MODEL,
        messages=[
            {"role":"system","content":instructions},
            {"role":"user","content":prompt}
        ],
        format="json",
        options={"temperature":0.7}
    )
    result=response.message.content.strip()
    if not result:
        raise RuntimeError("LLM response is empty.")
    try:
        return json.loads(result)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"LLM returned invalid JSON: {result}"
        ) from error
