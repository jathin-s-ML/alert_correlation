"""Custom exceptions for LLM-based Alert Correlation Agent."""


class AlertCorrelationError(Exception):
    """Base exception for alert correlation errors."""
    pass


class LLMClientError(AlertCorrelationError):
    """Raised when LLM API call fails."""
    pass


class PromptBuildError(AlertCorrelationError):
    """Raised when prompt construction fails."""
    pass


class ResponseParseError(AlertCorrelationError):
    """Raised when LLM response parsing fails."""
    pass


class ConfigurationError(AlertCorrelationError):
    """Raised when configuration is invalid."""
    pass

