"""
Fault key generation implementations.
Single Responsibility: Generate fault keys from features.
Liskov Substitution: HashFaultKeyGenerator can replace FaultKeyGenerator.
"""

import re
import hashlib
from typing import Dict, Any

from ..core.interfaces import IFaultKeyGenerator
from ..core.models import AlertFeatures


class FaultKeyGenerator(IFaultKeyGenerator):
    """
    Generates human-readable fault keys.
    
    Format: {org_id}:{service}:{alertname}:{grafana_folder}:{time_bucket}
    """
    
    SEPARATOR = ":"
    
    def generate(self, features: AlertFeatures) -> str:
        """Generate a fault key from alert features."""
        components = [
            str(features.org_id),
            self._normalize(features.service),
            self._normalize(features.alertname),
            self._normalize(features.grafana_folder),
            str(features.time_bucket)
        ]
        return self.SEPARATOR.join(components)
    
    def parse(self, fault_key: str) -> Dict[str, Any]:
        """Parse a fault key back into components."""
        parts = fault_key.split(self.SEPARATOR)
        if len(parts) != 5:
            raise ValueError(f"Invalid fault key format: {fault_key}")
        
        return {
            "org_id": int(parts[0]),
            "service": parts[1],
            "alertname": parts[2],
            "grafana_folder": parts[3],
            "time_bucket": int(parts[4])
        }
    
    def _normalize(self, value: str) -> str:
        """Normalize string value for fault key."""
        if not value:
            return "unknown"
        
        normalized = value.lower().strip()
        normalized = re.sub(r'\s+', '_', normalized)
        normalized = re.sub(r'[^a-z0-9_]', '', normalized)
        return normalized or "unknown"


class HashFaultKeyGenerator(IFaultKeyGenerator):
    """
    Generates hash-based fault keys for shorter, fixed-length keys.
    
    Liskov Substitution: Can replace FaultKeyGenerator where interface
    is used, but parse() will raise an error as hashes are one-way.
    """
    
    def __init__(self, hash_length: int = 16):
        """
        Initialize hash generator.
        
        Args:
            hash_length: Length of the hash output (default: 16 chars).
        """
        self._hash_length = hash_length
        self._readable_generator = FaultKeyGenerator()
    
    def generate(self, features: AlertFeatures) -> str:
        """Generate a hash-based fault key."""
        readable_key = self._readable_generator.generate(features)
        return hashlib.md5(readable_key.encode()).hexdigest()[:self._hash_length]
    
    def parse(self, fault_key: str) -> Dict[str, Any]:
        """
        Parse is not supported for hash keys.
        
        Raises:
            ValueError: Always, as hash keys cannot be parsed.
        """
        raise ValueError("Cannot parse hash-based fault keys")

