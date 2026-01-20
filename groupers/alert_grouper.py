"""
Alert grouping implementation.
Single Responsibility: Group alerts by fault key.
Dependency Inversion: Depends on interfaces, not concrete implementations.
"""

import logging
from typing import Dict, List, Any

from ..core.interfaces import IAlertGrouper, IFeatureExtractor, IFaultKeyGenerator
from ..core.models import FaultGroup
from ..core.exceptions import FeatureExtractionError

logger = logging.getLogger(__name__)


class AlertGrouper(IAlertGrouper):
    """
    Groups alerts by fault key.
    
    Dependency Inversion: Accepts interfaces for feature extraction
    and fault key generation, allowing different strategies.
    """
    
    def __init__(
        self,
        feature_extractor: IFeatureExtractor,
        fault_key_generator: IFaultKeyGenerator
    ):
        """
        Initialize the alert grouper.
        
        Args:
            feature_extractor: Feature extraction strategy (DIP).
            fault_key_generator: Fault key generation strategy (DIP).
        """
        self._feature_extractor = feature_extractor
        self._fault_key_generator = fault_key_generator
    
    def group(self, alerts: List[Dict[str, Any]]) -> Dict[str, FaultGroup]:
        """
        Group alerts by fault key.
        
        Args:
            alerts: List of raw alert payloads.
            
        Returns:
            Dictionary mapping fault keys to FaultGroup objects.
        """
        groups: Dict[str, FaultGroup] = {}
        processed = 0
        errors = 0
        
        for alert in alerts:
            try:
                features = self._feature_extractor.extract(alert)
                fault_key = self._fault_key_generator.generate(features)
                
                if fault_key not in groups:
                    groups[fault_key] = FaultGroup(
                        fault_key=fault_key,
                        org_id=features.org_id,
                        service=features.service,
                        alertname=features.alertname,
                        grafana_folder=features.grafana_folder,
                        time_bucket=features.time_bucket
                    )
                
                groups[fault_key].add_alert(alert, features.starts_at)
                processed += 1
                
            except FeatureExtractionError as e:
                logger.warning(f"Skipping alert due to extraction error: {e}")
                errors += 1
            except Exception as e:
                logger.error(f"Unexpected error processing alert: {e}", exc_info=True)
                errors += 1
        
        logger.info(f"Grouped {processed} alerts into {len(groups)} groups ({errors} errors)")
        return groups

