"""Main entry point for LLM-based Alert Correlation Agent demo."""

import json
import logging
import sys
from pathlib import Path

# Support running directly: python3 main.py
if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = "alert_correlation_llm"

from .agent import AlertCorrelationAgent
from .config import AgentConfig

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Sample alerts: 3 related (database) + 2 unrelated
# SAMPLE_ALERTS = [
#     # === 3 RELATED: Database Issues (should be grouped together) ===
#     {
#         "orgId": 1,
#         "labels": {"alertname": "PostgreSQL Connection Timeout", "grafana_folder": "Database Monitoring", "service": "postgres-primary"},
#         "status": "firing",
#         "startsAt": "2026-01-20T10:00:00Z",
#         "values": {"A": 15},
#         "annotations": {"summary": "Database connection timeout exceeded 10s"},
#         "fingerprint": "db001",
#     },
#     {
#         "orgId": 1,
#         "labels": {"alertname": "Connection Pool Exhausted", "grafana_folder": "Database Monitoring", "service": "postgres-primary"},
#         "status": "firing",
#         "startsAt": "2026-01-20T10:00:30Z",
#         "values": {"A": 0},
#         "annotations": {"summary": "No available connections in pool"},
#         "fingerprint": "db002",
#     },
#     {
#         "orgId": 1,
#         "labels": {"alertname": "Database CPU High", "grafana_folder": "Database Monitoring", "service": "postgres-primary"},
#         "status": "firing",
#         "startsAt": "2026-01-20T10:01:15Z",
#         "values": {"A": 95.5},
#         "annotations": {"summary": "Database CPU usage at 95.5%"},
#         "fingerprint": "db003",
#     },

#     # === 2 UNRELATED: Should each be in their own group ===
#     {
#         "orgId": 1,
#         "labels": {"alertname": "SSL Certificate Expiring", "grafana_folder": "Security", "domain": "api.example.com"},
#         "status": "firing",
#         "startsAt": "2026-01-20T10:10:00Z",
#         "values": {"A": 7},
#         "annotations": {"summary": "SSL certificate expires in 7 days"},
#         "fingerprint": "sec001",
#     },
#     {
#         "orgId": 1,
#         "labels": {"alertname": "Disk Space Low", "grafana_folder": "Infrastructure", "host": "web-server-01"},
#         "status": "firing",
#         "startsAt": "2026-01-20T10:15:00Z",
#         "values": {"A": 92},
#         "annotations": {"summary": "Disk usage at 92%"},
#         "fingerprint": "disk001",
#     },
# ]


SAMPLE_ALERTS=[
  {
    "orgId": 1,
    "labels": {
      "alertname": "Nginx Error",
      "grafana_folder": "Hotel Monitoring"
    },
    "status": "firing",
    "startsAt": "2026-01-20T01:47:10Z",
    "endsAt": "0001-01-01T00:00:00Z",
    "values": {"A": 0.5},
    "annotations": {},
    "fingerprint": "f1",
    "valueString": "[ var='A' value=0.5 ]",
    "panelURL": "",
    "dashboardURL": "",
    "generatorURL": ""
  },
  {
    "orgId": 1,
    "labels": {
      "alertname": "High5xxErrors",
      "grafana_folder": "Hotel Monitoring"
    },
    "status": "firing",
    "startsAt": "2026-01-20T01:48:15Z",
    "endsAt": "0001-01-01T00:00:00Z",
    "values": {"A": 100},
    "annotations": {},
    "fingerprint": "f2",
    "valueString": "[ var='A' value=100 ]",
    "panelURL": "",
    "dashboardURL": "",
    "generatorURL": ""
  },
  {
    "orgId": 1,
    "labels": {
      "alertname": "LatencyHigh",
      "grafana_folder": "Hotel Monitoring"
    },
    "status": "firing",
    "startsAt": "2026-01-20T01:49:30Z",
    "endsAt": "0001-01-01T00:00:00Z",
    "values": {"latency_ms": 1200},
    "annotations": {},
    "fingerprint": "f3",
    "valueString": "[ var='latency_ms' value=1200 ]",
    "panelURL": "",
    "dashboardURL": "",
    "generatorURL": ""
  },
  {
    "orgId": 1,
    "labels": {
      "alertname": "DatasourceNoData",
      "grafana_folder": "Hotel Monitoring"
    },
    "status": "firing",
    "startsAt": "2026-01-20T01:50:05Z",
    "endsAt": "0001-01-01T00:00:00Z",
    "values": {},
    "annotations": {},
    "fingerprint": "f4",
    "valueString": "",
    "panelURL": "",
    "dashboardURL": "",
    "generatorURL": ""
  },
  {
    "orgId": 1,
    "labels": {
      "alertname": "NoSeriesFound",
      "grafana_folder": "Hotel Monitoring"
    },
    "status": "firing",
    "startsAt": "2026-01-20T01:51:20Z",
    "endsAt": "0001-01-01T00:00:00Z",
    "values": {},
    "annotations": {},
    "fingerprint": "f5",
    "valueString": "",
    "panelURL": "",
    "dashboardURL": "",
    "generatorURL": ""
  }
]


def main():
    """Run the LLM-based alert correlation demo."""
    print("=" * 60)
    print("LLM-Based Alert Correlation Agent Demo")
    print("=" * 60)
    
    # Create agent with config (loaded from .env file)
    config = AgentConfig()
    
    print(f"\nConfig:")
    print(f"  Model: {config.llm_config.model_id}")
    print(f"  Region: {config.llm_config.region}")
    print(f"  Batch Size: {config.correlation_config.batch_size}")
    
    agent = AlertCorrelationAgent(config=config)
    
    # Process alerts
    print(f"\nProcessing {len(SAMPLE_ALERTS)} alerts with LLM...")
    print("-" * 60)
    
    try:
        result = agent.correlate(SAMPLE_ALERTS)
        
        # Output results
        print("\n📊 Correlation Results:")
        print(json.dumps(result.to_dict(), indent=2, default=str))
        
        print("\n📈 Summary:")
        print(f"  Total Groups: {result.total_groups}")
        print(f"  Total Alerts: {result.total_alerts}")
        print(f"  Services: {result.unique_services}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    main()

