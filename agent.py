"""LLM-based Alert Correlation Agent - Main orchestrator."""

import logging
from typing import Dict, List, Any, Optional

from .config import AgentConfig, LLMConfig, CorrelationConfig
from .core.models import CorrelationResult
from .core.interfaces import ILLMClient, IPromptBuilder, IResponseParser, ICorrelator
from .core.exceptions import AlertCorrelationError
from .llm import BedrockClient, CorrelationPromptBuilder, CorrelationResponseParser
from .services import AlertCorrelator

logger = logging.getLogger(__name__)


class AlertCorrelationAgent:
    """
    LLM-based Alert Correlation Agent.
    
    Uses AWS Bedrock Claude to intelligently group similar alerts
    based on service, temporal proximity, and semantic relationships.
    
    Example:
        >>> config = AgentConfig(llm_config=LLMConfig(region="us-west-2"))
        >>> agent = AlertCorrelationAgent(config)
        >>> result = agent.correlate(alerts)
        >>> print(result.to_dict())
    """
    
    def __init__(
        self,
        config: Optional[AgentConfig] = None,
        llm_client: Optional[ILLMClient] = None,
        prompt_builder: Optional[IPromptBuilder] = None,
        response_parser: Optional[IResponseParser] = None,
        correlator: Optional[ICorrelator] = None
    ):
        """
        Initialize the Alert Correlation Agent.
        
        Args:
            config: Agent configuration.
            llm_client: Custom LLM client (for testing/mocking).
            prompt_builder: Custom prompt builder.
            response_parser: Custom response parser.
            correlator: Custom correlator.
        """
        self._config = config or AgentConfig()
        
        # Initialize components (dependency injection)
        self._llm_client = llm_client or BedrockClient(self._config.llm_config)
        self._prompt_builder = prompt_builder or CorrelationPromptBuilder()
        self._response_parser = response_parser or CorrelationResponseParser()
        
        self._correlator = correlator or AlertCorrelator(
            llm_client=self._llm_client,
            prompt_builder=self._prompt_builder,
            response_parser=self._response_parser,
            batch_size=self._config.correlation_config.batch_size
        )
        
        logger.info(
            f"AlertCorrelationAgent initialized "
            f"(model={self._config.llm_config.model_id}, "
            f"batch_size={self._config.correlation_config.batch_size})"
        )
    
    @property
    def config(self) -> AgentConfig:
        """Agent configuration."""
        return self._config
    
    def correlate(self, alerts: List[Dict[str, Any]]) -> CorrelationResult:
        """
        Correlate and group alerts using LLM.
        
        Args:
            alerts: List of raw alert payloads from Grafana/Alertmanager.
            
        Returns:
            CorrelationResult containing grouped alerts.
            
        Raises:
            AlertCorrelationError: If correlation fails.
            ValueError: If alerts list is empty.
        """
        if not alerts:
            raise ValueError("Alerts list cannot be empty")
        
        logger.info(f"Processing {len(alerts)} alerts for LLM correlation")
        
        try:
            return self._correlator.correlate(alerts)
        except Exception as e:
            logger.error(f"Correlation failed: {e}", exc_info=True)
            raise AlertCorrelationError(f"Failed to correlate alerts: {e}") from e

