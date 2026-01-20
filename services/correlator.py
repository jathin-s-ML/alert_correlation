"""LLM-based alert correlator service."""

import logging
from typing import Dict, List, Any

from ..core.interfaces import ICorrelator, ILLMClient, IPromptBuilder, IResponseParser
from ..core.models import CorrelationResult, AlertGroup
from ..core.exceptions import AlertCorrelationError

logger = logging.getLogger(__name__)


class AlertCorrelator(ICorrelator):
    """
    LLM-based alert correlator.
    
    Uses a single LLM call to group similar alerts based on:
    - Service similarity
    - Temporal proximity
    - Semantic relationships
    """
    
    def __init__(
        self,
        llm_client: ILLMClient,
        prompt_builder: IPromptBuilder,
        response_parser: IResponseParser,
        batch_size: int = 10
    ):
        """
        Initialize the correlator.
        
        Args:
            llm_client: LLM client for API calls.
            prompt_builder: Builds prompts from alerts.
            response_parser: Parses LLM responses.
            batch_size: Maximum alerts per LLM call.
        """
        self._llm_client = llm_client
        self._prompt_builder = prompt_builder
        self._response_parser = response_parser
        self._batch_size = batch_size
    
    def correlate(self, alerts: List[Dict[str, Any]]) -> CorrelationResult:
        """
        Correlate and group alerts using LLM.
        
        Args:
            alerts: List of raw alert payloads.
            
        Returns:
            CorrelationResult with grouped alerts.
        """
        if not alerts:
            return CorrelationResult(groups=[], total_alerts=0)
        
        logger.info(f"Correlating {len(alerts)} alerts using LLM")
        
        all_groups: List[AlertGroup] = []
        raw_response = None
        
        # Process in batches
        for i in range(0, len(alerts), self._batch_size):
            batch = alerts[i:i + self._batch_size]
            batch_groups, raw_response = self._process_batch(batch, offset=i)
            all_groups.extend(batch_groups)
        
        return CorrelationResult(
            groups=all_groups,
            total_alerts=len(alerts),
            raw_llm_response=raw_response
        )
    
    def _process_batch(
        self,
        alerts: List[Dict[str, Any]],
        offset: int = 0
    ) -> tuple[List[AlertGroup], str]:
        """
        Process a batch of alerts.
        
        Args:
            alerts: Batch of alerts.
            offset: Index offset for alert indices.
            
        Returns:
            Tuple of (groups, raw_response).
        """
        try:
            # Build prompt
            prompt = self._prompt_builder.build_correlation_prompt(alerts)
            system_prompt = self._prompt_builder.get_system_prompt()
            
            # Call LLM
            logger.debug(f"Sending {len(alerts)} alerts to LLM")
            raw_response = self._llm_client.invoke(prompt, system_prompt)
            logger.debug(f"Received LLM response: {raw_response[:200]}...")
            
            # Parse response
            parsed = self._response_parser.parse_correlation_response(raw_response)
            
            # Build AlertGroup objects
            groups = self._response_parser.build_alert_groups(parsed, alerts)
            
            # Adjust indices if processing batches with offset
            if offset > 0:
                for group in groups:
                    group.alert_indices = [idx + offset for idx in group.alert_indices]
            
            logger.info(f"Created {len(groups)} groups from {len(alerts)} alerts")
            return groups, raw_response
            
        except Exception as e:
            logger.error(f"Failed to process batch: {e}", exc_info=True)
            raise AlertCorrelationError(f"Correlation failed: {e}") from e

