"""Single place where the OpenRouter key and embedding settings are resolved."""
import os

from dotenv import load_dotenv

load_dotenv()

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openrouter/openai/gpt-6-luna"
DEFAULT_EMBEDDING_MODEL = "openai/text-embedding-3-large"


def get_openrouter_key(api_key: str | None = None) -> str:
    """Return the key passed in, else OPENROUTER_API_KEY from the environment."""
    key = (api_key or "").strip() or os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise ValueError(
            "No OpenRouter API key found. Add one in the sidebar or set "
            "OPENROUTER_API_KEY in your .env file."
        )
    return key


def get_embedder_config(api_key: str | None = None, model: str | None = None) -> dict:
    """Embedding config that sends embedding calls to OpenRouter, not OpenAI.

    Used by the YouTube tool and by crew/agent memory.
    """
    return {
        "provider": "openrouter",
        "config": {
            "api_key": get_openrouter_key(api_key),
            "model_name": (model or "").strip() or DEFAULT_EMBEDDING_MODEL,
            "api_base": OPENROUTER_BASE_URL,
        },
    }