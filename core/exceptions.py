"""Custom exceptions for Alert Correlation Agent."""


class AlertCorrelationError(Exception):
    """Base exception for alert correlation errors."""
    pass


class FeatureExtractionError(AlertCorrelationError):
    """Raised when feature extraction fails."""
    pass


class InvalidAlertPayloadError(AlertCorrelationError):
    """Raised when alert payload is invalid or malformed."""
    pass


class ServiceDerivationError(AlertCorrelationError):
    """Raised when service cannot be derived from alert."""
    pass


class ConfigurationError(AlertCorrelationError):
    """Raised when configuration is invalid."""
    pass

