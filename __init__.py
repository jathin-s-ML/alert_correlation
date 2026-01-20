"""
LLM-based Alert Correlation Agent

Uses AWS Bedrock Claude to intelligently group similar alerts
based on service similarity, temporal proximity, and semantic relationships.

Example:
    >>> from alert_correlation_llm import AlertCorrelationAgent, AgentConfig
    >>> agent = AlertCorrelationAgent()
    >>> result = agent.correlate(alerts)
    >>> print(result.to_dict())
"""

from .agent import AlertCorrelationAgent
from .config import AgentConfig, LLMConfig, CorrelationConfig
from .core.models import GrafanaAlert, AlertLabels, AlertGroup, CorrelationResult
from .core.exceptions import (
    AlertCorrelationError,
    LLMClientError,
    PromptBuildError,
    ResponseParseError,
)

__version__ = "1.0.0"

__all__ = [
    "AlertCorrelationAgent",
    "AgentConfig",
    "LLMConfig",
    "CorrelationConfig",
    "GrafanaAlert",
    "AlertLabels",
    "AlertGroup",
    "CorrelationResult",
    "AlertCorrelationError",
    "LLMClientError",
    "PromptBuildError",
    "ResponseParseError",
]

