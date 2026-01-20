"""
Feature extraction from alert payloads.
Single Responsibility: Extract and transform alert features.
Dependency Inversion: Depends on IServiceExtractor interface.
"""

import logging
from datetime import datetime
from typing import Dict, Any

from ..core.interfaces import IFeatureExtractor, IServiceExtractor
from ..core.models import GrafanaAlert, AlertFeatures
from ..core.exceptions import FeatureExtractionError, InvalidAlertPayloadError

logger = logging.getLogger(__name__)


class FeatureExtractor(IFeatureExtractor):
    """
    Extracts features from Grafana alerts for fault key generation.
    
    Dependency Inversion: Accepts IServiceExtractor interface,
    allowing different service extraction strategies.
    """
    
    def __init__(
        self,
        service_extractor: IServiceExtractor,
        time_bucket_minutes: int = 5,
        default_folder: str = "unknown"
    ):
        """
        Initialize the feature extractor.
        
        Args:
            service_extractor: Service extraction strategy (DIP).
            time_bucket_minutes: Size of time bucket in minutes.
            default_folder: Default folder name when missing.
        """
        self._service_extractor = service_extractor
        self._time_bucket_seconds = time_bucket_minutes * 60
        self._default_folder = default_folder
    
    def extract(self, alert: Dict[str, Any]) -> AlertFeatures:
        """
        Extract features from a Grafana alert payload.
        
        Args:
            alert: Raw alert payload dictionary.
            
        Returns:
            AlertFeatures object with extracted data.
            
        Raises:
            InvalidAlertPayloadError: If payload is malformed.
            FeatureExtractionError: If extraction fails.
        """
        try:
            grafana_alert = self._parse_alert(alert)
            starts_at = self._parse_timestamp(grafana_alert.startsAt)
            
            return AlertFeatures(
                org_id=grafana_alert.orgId,
                service=self._extract_service(grafana_alert),
                alertname=grafana_alert.labels.alertname,
                grafana_folder=grafana_alert.labels.grafana_folder or self._default_folder,
                time_bucket=self._calculate_time_bucket(starts_at),
                starts_at=starts_at
            )
        except InvalidAlertPayloadError:
            raise
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}", exc_info=True)
            raise FeatureExtractionError(f"Failed to extract features: {e}") from e
    
    def _parse_alert(self, alert: Dict[str, Any]) -> GrafanaAlert:
        """Parse raw dict into GrafanaAlert model."""
        try:
            return GrafanaAlert(**alert)
        except Exception as e:
            raise InvalidAlertPayloadError(f"Invalid alert payload: {e}") from e
    
    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """Parse ISO 8601 timestamp string to datetime."""
        if timestamp_str.endswith('Z'):
            timestamp_str = timestamp_str[:-1] + '+00:00'
        
        try:
            return datetime.fromisoformat(timestamp_str)
        except ValueError:
            logger.warning(f"Invalid timestamp: {timestamp_str}, using current time")
            return datetime.utcnow()
    
    def _calculate_time_bucket(self, dt: datetime) -> int:
        """Calculate time bucket from datetime."""
        timestamp = int(dt.timestamp())
        return (timestamp // self._time_bucket_seconds) * self._time_bucket_seconds
    
    def _extract_service(self, alert: GrafanaAlert) -> str:
        """Extract service using injected service extractor."""
        labels_dict = alert.labels.model_dump()
        return self._service_extractor.extract(
            alertname=alert.labels.alertname,
            labels=labels_dict
        )

