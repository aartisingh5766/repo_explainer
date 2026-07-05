"""
Thin wrapper so agents never talk to a specific LLM SDK directly.
Swapping providers (Gemini <-> Groq <-> anything OpenAI-compatible)
only means editing this file.
"""
import time

from app.config import settings


def _call_gemini(prompt: str, system: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel(
        model_name=settings.GEMINI_MODEL,
        system_instruction=system,
    )
    response = model.generate_content(prompt)
    return response.text


def _call_groq(prompt: str, system: str) -> str:
    from groq import Groq

    client = Groq(api_key=settings.GROQ_API_KEY)
    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    return completion.choices[0].message.content


def generate(prompt: str, system: str = "You are a helpful assistant.") -> str:
    """Calls whichever provider is configured, with a couple of
    retries since free tiers occasionally rate-limit or hiccup."""
    provider_fn = _call_gemini if settings.LLM_PROVIDER == "gemini" else _call_groq

    last_error = None
    for attempt in range(3):
        try:
            return provider_fn(prompt, system)
        except Exception as exc:  # noqa: BLE001 - we want to retry on anything
            last_error = exc
            time.sleep(2 * (attempt + 1))  # simple backoff: 2s, 4s, 6s

    raise RuntimeError(f"LLM call failed after 3 attempts: {last_error}")
