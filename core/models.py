"""Domain models for LLM-based Alert Correlation Agent."""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from pydantic import BaseModel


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

    class Config:
        extra = "allow"


@dataclass
class AlertGroup:
    """A group of correlated alerts."""
    group_id: str
    service: str
    reason: str
    alerts: List[Dict[str, Any]] = field(default_factory=list)
    alert_indices: List[int] = field(default_factory=list)
    
    @property
    def count(self) -> int:
        return len(self.alerts)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "group_id": self.group_id,
            "service": self.service,
            "reason": self.reason,
            "alerts": self.alerts,
            "alert_indices": self.alert_indices,
            "count": self.count
        }


@dataclass
class CorrelationResult:
    """Result of LLM-based alert correlation."""
    groups: List[AlertGroup]
    total_alerts: int
    raw_llm_response: Optional[str] = None
    
    @property
    def total_groups(self) -> int:
        return len(self.groups)
    
    @property
    def unique_services(self) -> List[str]:
        return list({g.service for g in self.groups})
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "groups": [g.to_dict() for g in self.groups],
            "summary": {
                "total_groups": self.total_groups,
                "total_alerts": self.total_alerts,
                "unique_services": self.unique_services,
            }
        }

