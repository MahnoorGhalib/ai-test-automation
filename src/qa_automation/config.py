"""Settings from environment variables (or a .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:  # python-dotenv is optional
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO_APP_DIR = REPO_ROOT / "demo_app"


def _env(name: str, default: str):
    return field(default_factory=lambda: os.getenv(name, default))


@dataclass
class Settings:
    provider: str = _env("LLM_PROVIDER", "gemini")  # gemini | ollama | demo
    gemini_model: str = _env("GEMINI_MODEL", "gemini-2.5-flash")
    ollama_model: str = _env("OLLAMA_MODEL", "llama3.1:8b")
    ollama_url: str = _env("OLLAMA_BASE_URL", "http://localhost:11434")
    healing_log: str = _env("HEALING_LOG", "healing_log.jsonl")
