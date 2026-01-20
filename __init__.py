"""
Alert Correlation Agent

A SOLID-compliant agent for correlating and grouping alerts from 
Grafana/Alertmanager based on fault keys.

Example:
    >>> from alert_correlation_agent import AlertCorrelationAgent
    >>> agent = AlertCorrelationAgent()
    >>> result = agent.correlate(alerts)
    >>> print(result.to_dict())
"""

from .agent import AlertCorrelationAgent
from .factory import AgentFactory
from .config import AgentConfig, LLMConfig, CorrelationConfig, DEFAULT_CONFIG
from .core.models import (
    GrafanaAlert,
    AlertLabels,
    AlertFeatures,
    FaultGroup,
    CorrelationResult,
)
from .core.interfaces import (
    IFeatureExtractor,
    IFaultKeyGenerator,
    IAlertGrouper,
    IServiceExtractor,
)
from .core.exceptions import (
    AlertCorrelationError,
    FeatureExtractionError,
    InvalidAlertPayloadError,
    ServiceDerivationError,
)

__version__ = "1.0.0"

__all__ = [
    # Main classes
    "AlertCorrelationAgent",
    "AgentFactory",
    # Config
    "AgentConfig",
    "LLMConfig",
    "CorrelationConfig",
    "DEFAULT_CONFIG",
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

