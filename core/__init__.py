"""Core domain models and interfaces."""

from .models import GrafanaAlert, AlertLabels, AlertGroup, CorrelationResult
from .interfaces import ILLMClient, ICorrelator, IPromptBuilder, IResponseParser
from .exceptions import (
    AlertCorrelationError,
    LLMClientError,
    PromptBuildError,
    ResponseParseError,
)

__all__ = [
    "GrafanaAlert",
    "AlertLabels",
    "AlertGroup",
    "CorrelationResult",
    "ILLMClient",
    "ICorrelator",
    "IPromptBuilder",
    "IResponseParser",
    "AlertCorrelationError",
    "LLMClientError",
    "PromptBuildError",
    "ResponseParseError",
]

