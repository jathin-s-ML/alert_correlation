"""Response parser for LLM outputs."""

import json
import re
import logging
from typing import Dict, Any, List

from ..core.interfaces import IResponseParser
from ..core.exceptions import ResponseParseError
from ..core.models import AlertGroup

logger = logging.getLogger(__name__)


class CorrelationResponseParser(IResponseParser):
    """Parses LLM correlation responses into structured data."""
    
    def parse_correlation_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM correlation response.
        
        Args:
            response: Raw LLM response string.
            
        Returns:
            Parsed response with groups.
        """
        try:
            # Try to extract JSON from response
            json_str = self._extract_json(response)
            parsed = json.loads(json_str)
            
            # Validate structure
            if "groups" not in parsed:
                raise ResponseParseError("Response missing 'groups' key")
            
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Raw response: {response}")
            raise ResponseParseError(f"Invalid JSON in response: {e}") from e
        except Exception as e:
            logger.error(f"Failed to parse response: {e}")
            raise ResponseParseError(f"Failed to parse response: {e}") from e
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from text that might contain markdown or other content."""
        # Try to find JSON in code blocks
        code_block_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
        if code_block_match:
            return code_block_match.group(1).strip()
        
        # Try to find raw JSON object
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            return json_match.group(0)
        
        # Return as-is and let JSON parser handle it
        return text.strip()
    
    def build_alert_groups(
        self,
        parsed_response: Dict[str, Any],
        original_alerts: List[Dict[str, Any]]
    ) -> List[AlertGroup]:
        """
        Build AlertGroup objects from parsed response.
        
        Args:
            parsed_response: Parsed LLM response.
            original_alerts: Original alert payloads.
            
        Returns:
            List of AlertGroup objects.
        """
        groups = []
        
        for group_data in parsed_response.get("groups", []):
            alert_indices = group_data.get("alert_indices", [])
            
            # Get actual alerts for these indices
            alerts = []
            for idx in alert_indices:
                if 0 <= idx < len(original_alerts):
                    alerts.append(original_alerts[idx])
                else:
                    logger.warning(f"Invalid alert index: {idx}")
            
            group = AlertGroup(
                group_id=group_data.get("group_id", "Unknown"),
                service=group_data.get("service", "unknown"),
                reason=group_data.get("reason", ""),
                alerts=alerts,
                alert_indices=alert_indices
            )
            groups.append(group)
        
        return groups

