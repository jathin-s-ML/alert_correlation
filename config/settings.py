"""
Configuration settings for Alert Correlation Agent.
Single Responsibility: Configuration management only.
"""

from typing import Optional
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM configuration for the agent."""
    llm_type: str = "aws-bedrock-claude"
    api_key: Optional[str] = None
    region: str = "us-west-2"
    model_id: str = "us.anthropic.claude-haiku-4-5-20251001-v1:0"


class CorrelationConfig(BaseModel):
    """Configuration for alert correlation behavior."""
    time_bucket_minutes: int = Field(default=5, ge=1, le=60)
    use_hash_keys: bool = False
    service_extraction_mode: str = "rule_based"  # "rule_based" or "llm_assisted"
    default_service: str = "unknown"
    default_folder: str = "unknown"


class AgentConfig(BaseModel):
    """Main agent configuration."""
    primary_llm_config: LLMConfig = Field(default_factory=LLMConfig)
    correlation_config: CorrelationConfig = Field(default_factory=CorrelationConfig)
    
    @classmethod
    def from_dict(cls, config_dict: dict) -> "AgentConfig":
        """Create config from dictionary."""
        return cls(
            primary_llm_config=LLMConfig(**config_dict.get("primary_llm_config", {})),
            correlation_config=CorrelationConfig(**config_dict.get("correlation_config", {}))
        )


# Default configuration instance
DEFAULT_CONFIG = AgentConfig()

