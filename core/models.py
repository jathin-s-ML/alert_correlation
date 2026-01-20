"""
Domain models for Alert Correlation Agent.
Single Responsibility: Data representation only.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class AlertLabels(BaseModel):
    """Labels associated with a Grafana alert."""
    alertname: str
    grafana_folder: Optional[str] = None
    service: Optional[str] = None
    
    class Config:
        extra = "allow"


class GrafanaAlert(BaseModel):
    """Representation of a Grafana/Alertmanager alert payload."""
    orgId: int
    labels: AlertLabels
    status: str
    startsAt: str
    endsAt: Optional[str] = None
    values: Optional[Dict[str, Any]] = None
    annotations: Optional[Dict[str, Any]] = None
    fingerprint: Optional[str] = None
    valueString: Optional[str] = None
    panelURL: Optional[str] = None
    dashboardURL: Optional[str] = None
    generatorURL: Optional[str] = None

    class Config:
        extra = "allow"


class AlertFeatures(BaseModel):
    """Extracted features for fault key generation."""
    org_id: int
    service: str
    alertname: str
    grafana_folder: str
    time_bucket: int
    starts_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "org_id": self.org_id,
            "service": self.service,
            "alertname": self.alertname,
            "grafana_folder": self.grafana_folder,
            "time_bucket": self.time_bucket,
            "starts_at": self.starts_at.isoformat()
        }


@dataclass
class FaultGroup:
    """A group of correlated alerts sharing the same fault key."""
    fault_key: str
    org_id: int
    service: str
    alertname: str
    grafana_folder: str
    time_bucket: int
    alerts: List[Dict[str, Any]] = field(default_factory=list)
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    
    @property
    def count(self) -> int:
        return len(self.alerts)
    
    def add_alert(self, alert: Dict[str, Any], starts_at: datetime) -> None:
        """Add an alert to the group."""
        self.alerts.append(alert)
        
        if self.first_seen is None or starts_at < self.first_seen:
            self.first_seen = starts_at
        if self.last_seen is None or starts_at > self.last_seen:
            self.last_seen = starts_at
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "fault_key": self.fault_key,
            "org_id": self.org_id,
            "service": self.service,
            "alertname": self.alertname,
            "grafana_folder": self.grafana_folder,
            "time_bucket": self.time_bucket,
            "alerts": self.alerts,
            "count": self.count,
            "first_seen": self.first_seen.isoformat() if self.first_seen else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None
        }


@dataclass
class CorrelationResult:
    """Result of alert correlation operation."""
    groups: Dict[str, FaultGroup]
    total_alerts: int
    
    @property
    def total_groups(self) -> int:
        return len(self.groups)
    
    @property
    def unique_services(self) -> List[str]:
        return list({g.service for g in self.groups.values()})
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "groups": {k: v.to_dict() for k, v in self.groups.items()},
            "summary": {
                "total_groups": self.total_groups,
                "total_alerts": self.total_alerts,
                "unique_services": self.unique_services,
            }
        }
    
    def to_list(self) -> List[Dict[str, Any]]:
        return [g.to_dict() for g in self.groups.values()]

