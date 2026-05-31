"""
Shared LLM Client Factory.
Centralizes Google Gemini client creation so all agents
use the same configuration.
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# ──────────────────────────────────────────────
#  GEMINI CLIENT CONFIGURATION
# ──────────────────────────────────────────────

_GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
_MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

if _GEMINI_API_KEY:
    genai.configure(api_key=_GEMINI_API_KEY)


def get_llm_client() -> genai.GenerativeModel:
    """
    Returns a configured Gemini GenerativeModel instance.
    All agents call this factory to get the LLM client.
    
    Generation config:
    - temperature=0.7  → balanced creativity vs. precision
    - max_output_tokens=2048 → sufficient for detailed agent responses
    """
    if not _GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Please add it to your .env file. "
            "Get a free key at: https://aistudio.google.com/app/apikey"
        )

    generation_config = genai.types.GenerationConfig(
        temperature=0.7,
        max_output_tokens=2048,
        top_p=0.9,
    )

    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
    ]

    model = genai.GenerativeModel(
        model_name=_MODEL_NAME,
        generation_config=generation_config,
        safety_settings=safety_settings,
    )

    return model


async def generate_text(prompt: str) -> str:
    """
    Async wrapper for Gemini text generation.
    Returns the generated text string.
    """
    import asyncio

    model = get_llm_client()

    # Run synchronous Gemini call in a thread pool to avoid blocking event loop
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None,
        lambda: model.generate_content(prompt)
    )

    return response.text.strip()
