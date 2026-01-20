"""
Abstract interfaces following Interface Segregation Principle (ISP).
Depend on abstractions, not concretions (DIP).
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any

from .models import AlertFeatures, FaultGroup


class IServiceExtractor(ABC):
    """Interface for service extraction from alerts."""
    
    @abstractmethod
    def extract(self, alertname: str, labels: Dict[str, Any]) -> str:
        """
        Extract service name from alert data.
        
        Args:
            alertname: Name of the alert.
            labels: Alert labels dictionary.
            
        Returns:
            Extracted service name.
        """
        pass


class IFeatureExtractor(ABC):
    """Interface for extracting features from alerts."""
    
    @abstractmethod
    def extract(self, alert: Dict[str, Any]) -> AlertFeatures:
        """
        Extract features from a raw alert payload.
        
        Args:
            alert: Raw alert payload dictionary.
            
        Returns:
            AlertFeatures object with extracted data.
        """
        pass


class IFaultKeyGenerator(ABC):
    """Interface for generating fault keys."""
    
    @abstractmethod
    def generate(self, features: AlertFeatures) -> str:
        """
        Generate a fault key from alert features.
        
        Args:
            features: Extracted alert features.
            
        Returns:
            Fault key string.
        """
        pass
    
    @abstractmethod
    def parse(self, fault_key: str) -> Dict[str, Any]:
        """
        Parse a fault key back into components.
        
        Args:
            fault_key: The fault key string.
            
        Returns:
            Dictionary with parsed components.
        """
        pass


class IAlertGrouper(ABC):
    """Interface for grouping alerts."""
    
    @abstractmethod
    def group(self, alerts: List[Dict[str, Any]]) -> Dict[str, FaultGroup]:
        """
        Group alerts by fault key.
        
        Args:
            alerts: List of raw alert payloads.
            
        Returns:
            Dictionary mapping fault keys to FaultGroup objects.
        """
        pass

