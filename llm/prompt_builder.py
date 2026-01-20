"""Prompt builder for alert correlation."""

import json
from typing import Dict, List, Any

from ..core.interfaces import IPromptBuilder

SYSTEM_PROMPT = """You are an Alert Correlation Agent specialized in analyzing and grouping alerts from monitoring systems like Grafana and Alertmanager.

Your task is to analyze incoming alerts and group SIMILAR alerts together based on:
1. **Same/Related Service**: Alerts affecting the same service or related services
2. **Temporal Proximity**: Alerts occurring within a similar time window (within 5 minutes)
3. **Semantic Relationship**: Alerts that are logically related (e.g., "Nginx Error" and "High5xxErrors" might indicate the same underlying issue)

For each group, provide:
- A unique group_id (e.g., "G1", "G2")
- The service name that best describes the group
- A brief reason explaining why these alerts are grouped together
- The indices of alerts belonging to this group (0-based)

If an alert doesn't match any other alerts, put it in its own group.

IMPORTANT: Respond ONLY with valid JSON in the exact format specified. No additional text."""


USER_PROMPT_TEMPLATE = """Analyze and group the following {count} alerts based on service similarity, temporal proximity, and semantic relationships.

ALERTS:
{alerts_json}

Respond with ONLY valid JSON in this exact format:
{{
  "groups": [
    {{
      "group_id": "G1",
      "service": "service_name",
      "reason": "Brief explanation of why these alerts are grouped",
      "alert_indices": [0, 1, 2]
    }}
  ]
}}"""


class CorrelationPromptBuilder(IPromptBuilder):
    """Builds prompts for LLM-based alert correlation."""
    
    def build_correlation_prompt(self, alerts: List[Dict[str, Any]]) -> str:
        """
        Build correlation prompt from alerts.
        
        Args:
            alerts: List of alert dictionaries.
            
        Returns:
            Formatted prompt string.
        """
        # Format alerts for the prompt
        formatted_alerts = []
        for i, alert in enumerate(alerts):
            formatted = {
                "index": i,
                "alertname": alert.get("labels", {}).get("alertname", "Unknown"),
                "grafana_folder": alert.get("labels", {}).get("grafana_folder", "Unknown"),
                "service": alert.get("labels", {}).get("service"),
                "status": alert.get("status", "unknown"),
                "startsAt": alert.get("startsAt", ""),
                "values": alert.get("values")
            }
            formatted_alerts.append(formatted)
        
        alerts_json = json.dumps(formatted_alerts, indent=2)
        
        return USER_PROMPT_TEMPLATE.format(
            count=len(alerts),
            alerts_json=alerts_json
        )
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for correlation."""
        return SYSTEM_PROMPT

