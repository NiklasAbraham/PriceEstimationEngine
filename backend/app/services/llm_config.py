import redis as sync_redis
from app.config import settings

_PROVIDER_KEY = "llm:provider"
_MODEL_KEY = "llm:model"

DEFAULT_OLLAMA_MODEL = "llama3.2"
ANTHROPIC_MODEL = "claude-sonnet-4-6"

OLLAMA_SUGGESTED_MODELS = [
    "llama3.2",
    "llama3.1",
    "qwen2.5:7b",
    "qwen2.5:14b",
    "mistral",
    "mixtral",
    "gemma2",
]


def _redis():
    return sync_redis.from_url(settings.redis_url, decode_responses=True)


def get_llm_provider() -> str:
    r = _redis()
    val = r.get(_PROVIDER_KEY)
    r.close()
    return val or settings.llm_provider


def get_llm_model(provider: str) -> str:
    r = _redis()
    val = r.get(_MODEL_KEY)
    r.close()
    if val:
        return val
    return settings.ollama_model if provider == "ollama" else ANTHROPIC_MODEL


def set_llm_config(provider: str, model: str | None = None) -> dict:
    r = _redis()
    r.set(_PROVIDER_KEY, provider)
    resolved_model = model or (settings.ollama_model if provider == "ollama" else ANTHROPIC_MODEL)
    r.set(_MODEL_KEY, resolved_model)
    r.close()
    return {"provider": provider, "model": resolved_model}


def get_llm_config() -> dict:
    provider = get_llm_provider()
    model = get_llm_model(provider)
    return {"provider": provider, "model": model}
