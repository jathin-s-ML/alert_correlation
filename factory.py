"""
Factory for creating agent components with dependency injection.
Single Responsibility: Object creation and wiring.
"""

from typing import Optional

from .config import AgentConfig, DEFAULT_CONFIG
from .core.interfaces import IFeatureExtractor, IFaultKeyGenerator, IAlertGrouper, IServiceExtractor
from .extractors import RuleBasedServiceExtractor, FeatureExtractor
from .generators import FaultKeyGenerator, HashFaultKeyGenerator
from .groupers import AlertGrouper


class AgentFactory:
    """
    Factory for creating alert correlation components.
    
    Centralizes dependency injection and component wiring.
    Open/Closed: Add new factory methods for new implementations.
    """
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize the factory.
        
        Args:
            config: Agent configuration. Uses defaults if None.
        """
        self._config = config or DEFAULT_CONFIG
    
    @property
    def config(self) -> AgentConfig:
        return self._config
    
    def create_service_extractor(self) -> IServiceExtractor:
        """Create a service extractor based on config."""
        return RuleBasedServiceExtractor(
            default_service=self._config.correlation_config.default_service
        )
    
    def create_feature_extractor(
        self,
        service_extractor: Optional[IServiceExtractor] = None
    ) -> IFeatureExtractor:
        """
        Create a feature extractor.
        
        Args:
            service_extractor: Optional service extractor. Creates one if None.
        """
        if service_extractor is None:
            service_extractor = self.create_service_extractor()
        
        return FeatureExtractor(
            service_extractor=service_extractor,
            time_bucket_minutes=self._config.correlation_config.time_bucket_minutes,
            default_folder=self._config.correlation_config.default_folder
        )
    
    def create_fault_key_generator(self) -> IFaultKeyGenerator:
        """Create a fault key generator based on config."""
        if self._config.correlation_config.use_hash_keys:
            return HashFaultKeyGenerator()
        return FaultKeyGenerator()
    
    def create_alert_grouper(
        self,
        feature_extractor: Optional[IFeatureExtractor] = None,
        fault_key_generator: Optional[IFaultKeyGenerator] = None
    ) -> IAlertGrouper:
        """
        Create an alert grouper.
        
        Args:
            feature_extractor: Optional. Creates one if None.
            fault_key_generator: Optional. Creates one if None.
        """
        if feature_extractor is None:
            feature_extractor = self.create_feature_extractor()
        if fault_key_generator is None:
            fault_key_generator = self.create_fault_key_generator()
        
        return AlertGrouper(
            feature_extractor=feature_extractor,
            fault_key_generator=fault_key_generator
        )

