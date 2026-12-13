"""Configuration for the local OpenAI-compatible RODA backend."""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    base_url: str
    model: str
    api_key: str | None
    timeout: int
    max_tool_rounds: int

    @classmethod
    def from_env(cls) -> "Settings":
        model = os.environ.get("RODA_MODEL", "").strip()
        if not model:
            raise ValueError("RODA_MODEL is required. Set it to a model installed in your local backend.")
        try:
            timeout = int(os.environ.get("RODA_TIMEOUT", "120"))
            max_rounds = int(os.environ.get("RODA_MAX_TOOL_ROUNDS", "4"))
        except ValueError as exc:
            raise ValueError("RODA_TIMEOUT and RODA_MAX_TOOL_ROUNDS must be integers.") from exc
        if timeout < 1:
            raise ValueError("RODA_TIMEOUT must be at least 1 second.")
        if not 1 <= max_rounds <= 8:
            raise ValueError("RODA_MAX_TOOL_ROUNDS must be between 1 and 8.")
        return cls(
            base_url=os.environ.get("RODA_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/"),
            model=model,
            api_key=os.environ.get("RODA_API_KEY") or None,
            timeout=timeout,
            max_tool_rounds=max_rounds,
        )
