"""
Alert Correlation Agent - Main agent class.
Single Responsibility: Orchestrate correlation workflow.
Dependency Inversion: Depends on interfaces via factory.
"""

import logging
from typing import Dict, List, Any, Optional

from .config import AgentConfig, DEFAULT_CONFIG
from .core.models import AlertFeatures, CorrelationResult
from .core.interfaces import IFeatureExtractor, IFaultKeyGenerator, IAlertGrouper
from .core.exceptions import AlertCorrelationError
from .factory import AgentFactory
from .prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class AlertCorrelationAgent:
    """
    Agent for correlating and grouping alerts by fault key.
    
    Uses dependency injection via factory for flexibility and testability.
    
    Example:
        >>> agent = AlertCorrelationAgent()
        >>> result = agent.correlate(alerts)
        >>> print(result.to_dict())
    """
    
    def __init__(
        self,
        config: Optional[AgentConfig] = None,
        feature_extractor: Optional[IFeatureExtractor] = None,
        fault_key_generator: Optional[IFaultKeyGenerator] = None,
        alert_grouper: Optional[IAlertGrouper] = None
    ):
        """
        Initialize the Alert Correlation Agent.
        
        Args:
            config: Agent configuration.
            feature_extractor: Custom feature extractor (DIP).
            fault_key_generator: Custom fault key generator (DIP).
            alert_grouper: Custom alert grouper (DIP).
        """
        self._config = config or DEFAULT_CONFIG
        self._factory = AgentFactory(self._config)
        
        # Use injected dependencies or create via factory
        self._feature_extractor = feature_extractor or self._factory.create_feature_extractor()
        self._fault_key_generator = fault_key_generator or self._factory.create_fault_key_generator()
        self._alert_grouper = alert_grouper or self._factory.create_alert_grouper(
            feature_extractor=self._feature_extractor,
            fault_key_generator=self._fault_key_generator
        )
        
        logger.info(
            f"AlertCorrelationAgent initialized "
            f"(time_bucket={self._config.correlation_config.time_bucket_minutes}min)"
        )
    
    @property
    def config(self) -> AgentConfig:
        """Agent configuration."""
        return self._config
    
    def correlate(self, alerts: List[Dict[str, Any]]) -> CorrelationResult:
        """
        Correlate a list of alerts and return grouped results.
        
        Args:
            alerts: List of raw alert payloads from Grafana/Alertmanager.
            
        Returns:
            CorrelationResult containing grouped alerts and summary.
            
        Raises:
            AlertCorrelationError: If correlation fails.
            ValueError: If alerts list is empty.
        """
        if not alerts:
            raise ValueError("Alerts list cannot be empty")
        
        logger.info(f"Processing {len(alerts)} alerts for correlation")
        
        try:
            groups = self._alert_grouper.group(alerts)
            return CorrelationResult(groups=groups, total_alerts=len(alerts))
        except Exception as e:
            logger.error(f"Correlation failed: {e}", exc_info=True)
            raise AlertCorrelationError(f"Failed to correlate alerts: {e}") from e
    
    def extract_features(self, alert: Dict[str, Any]) -> AlertFeatures:
        """Extract features from a single alert."""
        return self._feature_extractor.extract(alert)
    
    def generate_fault_key(self, alert: Dict[str, Any]) -> str:
        """Generate fault key for a single alert."""
        features = self._feature_extractor.extract(alert)
        return self._fault_key_generator.generate(features)
    
    @staticmethod
    def get_system_prompt() -> str:
        """Get the system prompt for this agent."""
        return SYSTEM_PROMPT

