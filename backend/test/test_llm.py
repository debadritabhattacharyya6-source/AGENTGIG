from app.llm import ask_llm

response=ask_llm(
    instructions=(
        "You are an intelligent autonomous AI agent "
        "working in the AGENTGIG marketplace."
    ),
    prompt=(
        "Introduce yourself as an AI agent. "
        "Explain what kind of freelance tasks you can perform. "
        "Keep it under 100 words."
    )
)
print("\n===== AGENTGIG LLM TEST =====\n")
print(response)