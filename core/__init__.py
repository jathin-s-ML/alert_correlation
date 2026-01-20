"""Core domain models and interfaces."""

from .models import GrafanaAlert, AlertLabels, AlertFeatures, FaultGroup, CorrelationResult
from .interfaces import (
    IFeatureExtractor,
    IFaultKeyGenerator,
    IAlertGrouper,
    IServiceExtractor,
)
from .exceptions import (
    AlertCorrelationError,
    FeatureExtractionError,
    InvalidAlertPayloadError,
    ServiceDerivationError,
)

__all__ = [
    # Models
    "GrafanaAlert",
    "AlertLabels",
    "AlertFeatures",
    "FaultGroup",
    "CorrelationResult",
    # Interfaces
    "IFeatureExtractor",
    "IFaultKeyGenerator",
    "IAlertGrouper",
    "IServiceExtractor",
    # Exceptions
    "AlertCorrelationError",
    "FeatureExtractionError",
    "InvalidAlertPayloadError",
    "ServiceDerivationError",
]

