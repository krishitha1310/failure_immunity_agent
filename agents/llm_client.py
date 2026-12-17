import os
from typing import Dict, List
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"


def get_groq_model() -> str:
    return os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL).strip() or DEFAULT_GROQ_MODEL


def generate_chat_response(
    messages: List[Dict[str, str]],
    model: str | None = None,
    temperature: float = 0.2,
) -> str:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    target_model = (model or get_groq_model()).strip()

    if not api_key:
        user_text = messages[-1]["content"] if messages else ""
        return (
            f"[Offline Mock LLM - No GROQ_API_KEY set] "
            f"Verify actual transaction status before acting. Context: {user_text[:180]}"
        )

    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=target_model,
        messages=messages,
        temperature=temperature,
    )
    content = completion.choices[0].message.content
    return (content or "").strip()