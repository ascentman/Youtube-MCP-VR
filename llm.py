import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_BASE_URL = "https://openrouter.ai/api/v1"
_SYSTEM = (
    "You are a precise content extraction assistant. "
    "Always produce the requested output immediately and directly. "
    "Never ask clarifying questions. Never offer options or alternatives. "
    "Never explain what you are about to do. Output only the result, nothing else."
)
_DEFAULT_MODELS = [
    "google/gemma-4-31b-it:free",
    "mistralai/mistral-7b-instruct:free",
]


def _load_models() -> list[str]:
    raw = os.getenv("OPENROUTER_MODELS", "")
    if raw.strip():
        return [m.strip() for m in raw.split(",") if m.strip()]
    return _DEFAULT_MODELS


class LLMClient:
    def __init__(self) -> None:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError("OPENROUTER_API_KEY not set — copy .env.example to .env and add your key")
        self._client = OpenAI(base_url=_BASE_URL, api_key=api_key)
        self._models = _load_models()

    def generate(self, prompt: str) -> str:
        last_error: Exception | None = None
        for model in self._models:
            try:
                response = self._client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": _SYSTEM},
                        {"role": "user", "content": prompt},
                    ],
                )
                return response.choices[0].message.content
            except Exception as e:
                last_error = e
                continue
        raise RuntimeError(f"All models failed. Last error: {last_error}")


client = LLMClient()
