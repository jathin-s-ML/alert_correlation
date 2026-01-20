"""
Main entry point for Alert Correlation Agent demo.
"""

import json
import logging
import sys
from pathlib import Path

# Support running directly: python3 main.py
if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = "alert_correlation_agent"

from .agent import AlertCorrelationAgent
from .config import AgentConfig, LLMConfig, CorrelationConfig

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Sample alerts from user's example
SAMPLE_ALERTS = [
    {
        "orgId": 1,
        "labels": {"alertname": "Nginx Error", "grafana_folder": "Hotel Monitoring"},
        "status": "firing",
        "startsAt": "2026-01-20T01:47:10Z",
        "endsAt": "0001-01-01T00:00:00Z",
        "values": {"A": 0.5},
        "annotations": {},
        "fingerprint": "f1",
    },
    {
        "orgId": 1,
        "labels": {"alertname": "High5xxErrors", "grafana_folder": "Hotel Monitoring"},
        "status": "firing",
        "startsAt": "2026-01-20T01:48:15Z",
        "endsAt": "0001-01-01T00:00:00Z",
        "values": {"A": 100},
        "annotations": {},
        "fingerprint": "f2",
    },
    {
        "orgId": 1,
        "labels": {"alertname": "LatencyHigh", "grafana_folder": "Hotel Monitoring"},
        "status": "firing",
        "startsAt": "2026-01-20T01:49:30Z",
        "endsAt": "0001-01-01T00:00:00Z",
        "values": {"latency_ms": 1200},
        "annotations": {},
        "fingerprint": "f3",
    },
    {
        "orgId": 1,
        "labels": {"alertname": "DatasourceNoData", "grafana_folder": "Hotel Monitoring"},
        "status": "firing",
        "startsAt": "2026-01-20T01:50:05Z",
        "endsAt": "0001-01-01T00:00:00Z",
        "values": None,
        "annotations": {},
        "fingerprint": "f4",
    },
    {
        "orgId": 1,
        "labels": {"alertname": "NoSeriesFound", "grafana_folder": "Hotel Monitoring"},
        "status": "firing",
        "startsAt": "2026-01-20T01:51:20Z",
        "endsAt": "0001-01-01T00:00:00Z",
        "values": None,
        "annotations": {},
        "fingerprint": "f5",
    },
]


def main():
    """Run the alert correlation demo."""
    print("=" * 60)
    print("Alert Correlation Agent Demo (SOLID Refactored)")
    print("=" * 60)
    
    # Create agent with config
    config = AgentConfig(
        primary_llm_config=LLMConfig(
            llm_type="aws-bedrock-claude",
            region="us-west-2",
            model_id="us.anthropic.claude-haiku-4-5-20251001-v1:0"
        ),
        correlation_config=CorrelationConfig(
            time_bucket_minutes=5,
            use_hash_keys=False
        )
    )
    
    agent = AlertCorrelationAgent(config=config)
    
    # Process alerts
    print(f"\nProcessing {len(SAMPLE_ALERTS)} alerts...")
    print("-" * 60)
    
    result = agent.correlate(SAMPLE_ALERTS)
    
    # Output results
    print("\n📊 Correlation Results:")
    print(json.dumps(result.to_dict(), indent=2, default=str))
    
    print("\n📈 Summary:")
    print(f"  Total Groups: {result.total_groups}")
    print(f"  Total Alerts: {result.total_alerts}")
    print(f"  Services: {result.unique_services}")


if __name__ == "__main__":
    main()

