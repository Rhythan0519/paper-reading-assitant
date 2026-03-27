from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal


Provider = Literal["openai", "openai-compatible", "local"]


@dataclass
class PipelineConfig:
    pdf_path: Path
    output_root: Path
    use_llm: bool = False
    model: str = "gpt-4.1-mini"
    provider: Provider = "openai"
    base_url: str | None = None
    api_key_override: str | None = None
    max_excerpt_chars: int = 4000

    @property
    def api_key(self) -> str | None:
        if self.api_key_override:
            return self.api_key_override
        if self.provider == "openai":
            return os.getenv("OPENAI_API_KEY")
        if self.provider == "openai-compatible":
            return os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
        if self.provider == "local":
            return os.getenv("LOCAL_LLM_API_KEY") or os.getenv("LLM_API_KEY") or "dummy"
        return None

    @property
    def resolved_base_url(self) -> str | None:
        if self.base_url:
            return self.base_url
        if self.provider == "openai":
            return None
        if self.provider == "openai-compatible":
            return os.getenv("LLM_BASE_URL")
        if self.provider == "local":
            return os.getenv("LOCAL_LLM_BASE_URL") or "http://localhost:11434/v1"
        return None

    @property
    def llm_enabled(self) -> bool:
        return self.use_llm and bool(self.api_key) and (self.provider == "openai" or bool(self.resolved_base_url))
