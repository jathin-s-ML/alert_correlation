"""Configuration settings for LLM-based Alert Correlation Agent."""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load .env file from package directory
_package_dir = Path(__file__).resolve().parent.parent
_env_file = _package_dir / ".env"
if _env_file.exists():
    load_dotenv(_env_file)


class LLMConfig(BaseModel):
    """LLM configuration for AWS Bedrock."""
    llm_type: str = Field(default_factory=lambda: os.getenv("LLM_TYPE", "aws-bedrock-claude"))
    api_key: Optional[str] = Field(default_factory=lambda: os.getenv("API_KEY"))
    region: str = Field(default_factory=lambda: os.getenv("REGION", "us-west-2"))
    model_id: str = Field(default_factory=lambda: os.getenv("MODEL_ID", "us.anthropic.claude-haiku-4-5-20251001-v1:0"))
    max_tokens: int = 4096
    temperature: float = 0.0  # Deterministic for consistency


class CorrelationConfig(BaseModel):
    """Configuration for alert correlation behavior."""
    batch_size: int = Field(default=10, ge=1, le=100)
    time_window_minutes: int = Field(default=5, ge=1, le=60)


class AgentConfig(BaseModel):
    """Main agent configuration."""
    llm_config: LLMConfig = Field(default_factory=LLMConfig)
    correlation_config: CorrelationConfig = Field(default_factory=CorrelationConfig)

    @classmethod
    def from_dict(cls, config_dict: dict) -> "AgentConfig":
        """Create config from dictionary."""
        return cls(
            llm_config=LLMConfig(**config_dict.get("llm_config", {})),
            correlation_config=CorrelationConfig(**config_dict.get("correlation_config", {}))
        )

