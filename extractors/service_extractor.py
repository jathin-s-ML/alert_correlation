"""
Service extraction implementations.
Single Responsibility: Extract service name from alert data.
Open/Closed: Can add new extractors without modifying existing ones.
"""

import re
from typing import Dict, Any, List, Tuple

from ..core.interfaces import IServiceExtractor


class RuleBasedServiceExtractor(IServiceExtractor):
    """
    Rule-based service extractor using regex patterns.
    
    Follows Open/Closed Principle - extend by adding patterns,
    not modifying existing code.
    """
    
    # Default service patterns (can be extended)
    DEFAULT_PATTERNS: List[Tuple[str, str]] = [
        (r'^(nginx)\s', 'nginx'),
        (r'^(redis)\s', 'redis'),
        (r'^(mysql)\s', 'mysql'),
        (r'^(postgres)', 'postgres'),
        (r'^(kafka)\s', 'kafka'),
        (r'^(elasticsearch)', 'elasticsearch'),
        (r'^(mongodb)', 'mongodb'),
        (r'^(api)\s', 'api'),
        (r'^(http)\s', 'http'),
        (r'(cpu)', 'cpu'),
        (r'(memory)', 'memory'),
        (r'(disk)', 'disk'),
        (r'(network)', 'network'),
        (r'(5xx|4xx)', 'http'),
        (r'(error)', 'error'),
        (r'(latency|slow)', 'latency'),
        (r'(timeout)', 'timeout'),
        (r'(connection)', 'connection'),
        (r'(datasource)', 'datasource'),
        (r'(series)', 'timeseries'),
    ]
    
    def __init__(
        self,
        patterns: List[Tuple[str, str]] = None,
        default_service: str = "unknown"
    ):
        """
        Initialize the service extractor.
        
        Args:
            patterns: Custom regex patterns. Uses defaults if None.
            default_service: Fallback service name.
        """
        self._patterns = patterns or self.DEFAULT_PATTERNS
        self._default_service = default_service
    
    def extract(self, alertname: str, labels: Dict[str, Any]) -> str:
        """
        Extract service name from alert data.
        
        Priority:
        1. Explicit 'service' label
        2. Pattern matching on alertname
        3. First word of alertname
        4. Default service name
        """
        # Check for explicit service label
        if labels.get("service"):
            return self._normalize(labels["service"])
        
        # Try pattern matching
        alertname_lower = alertname.lower()
        for pattern, service in self._patterns:
            if re.search(pattern, alertname_lower, re.IGNORECASE):
                return service
        
        # Fallback to first word
        if alertname:
            first_word = alertname.split()[0]
            return self._normalize(first_word)
        
        return self._default_service
    
    def _normalize(self, value: str) -> str:
        """Normalize service name to lowercase alphanumeric with underscores."""
        normalized = value.lower().strip()
        normalized = re.sub(r'\s+', '_', normalized)
        normalized = re.sub(r'[^a-z0-9_]', '', normalized)
        return normalized or self._default_service
    
    def add_pattern(self, pattern: str, service: str) -> None:
        """Add a new pattern (Open/Closed - extension point)."""
        self._patterns.append((pattern, service))

