# LLM-Based Alert Correlation Agent

An intelligent alert correlation system that uses AWS Bedrock Claude to group similar alerts from Grafana/Alertmanager.

## Overview

This agent analyzes incoming alerts and groups them based on intelligent correlation rather than simple rule-based matching. It uses a Large Language Model (LLM) to understand the semantic meaning of alerts and identify related issues.

## How Correlation Works

### Grouping Criteria

The LLM groups alerts based on three main factors:

| Factor | Description | Example |
|--------|-------------|---------|
| **Service Similarity** | Alerts from the same or related services | `PostgreSQL Connection Timeout` + `Connection Pool Exhausted` (both postgres-primary) |
| **Temporal Proximity** | Alerts occurring within a 5-minute time window | Alerts at 10:00:00, 10:00:30, 10:01:15 grouped together |
| **Semantic Relationship** | Alerts that are logically related even if from different sources | `Nginx Error` + `High5xxErrors` (both indicate HTTP issues) |

### Flow Diagram

```
┌─────────────────────┐
│   Incoming Alerts   │
│   (JSON Payload)    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Parse & Validate  │
│   (Pydantic Models) │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Build Prompt      │
│   (PromptBuilder)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   LLM Call          │
│   (AWS Bedrock)     │◄── Single call per batch (max 10 alerts)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Parse Response    │
│   (ResponseParser)  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   CorrelationResult │
│   (Grouped Alerts)  │
└─────────────────────┘
```

### Single LLM Call Architecture

The agent sends all alerts (up to batch size) in a **single LLM call** for efficiency:

1. **Prompt Construction**: Alerts are formatted into a structured JSON prompt
2. **System Instructions**: LLM receives instructions on grouping criteria
3. **JSON Response**: LLM returns structured groups with reasoning
4. **Parsing**: Response is parsed into `AlertGroup` objects

## Configuration

Configuration is loaded from `.env` file:

```env
LLM_TYPE=aws-bedrock-claude
API_KEY=<your-aws-bedrock-bearer-token>
REGION=us-west-2
MODEL_ID=us.anthropic.claude-haiku-4-5-20251001-v1:0
```

### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 10 | Maximum alerts per LLM call |
| `time_window_minutes` | 5 | Time window for temporal grouping |
| `temperature` | 0.0 | LLM temperature (0 = deterministic) |

## Output Structure

```json
{
  "groups": [
    {
      "group_id": "G1",
      "service": "postgres-primary",
      "reason": "All alerts from same PostgreSQL service within 1 minute",
      "alerts": [...],
      "alert_indices": [0, 1, 2],
      "count": 3
    }
  ],
  "summary": {
    "total_groups": 3,
    "total_alerts": 5,
    "unique_services": ["postgres-primary", "ssl-certificates", "infrastructure"]
  }
}
```

## Usage

```python
from alert_correlation_llm import AlertCorrelationAgent, AgentConfig

# Config loaded from .env
config = AgentConfig()
agent = AlertCorrelationAgent(config=config)

# Correlate alerts
alerts = [...]  # List of Grafana alert payloads
result = agent.correlate(alerts)

print(f"Groups: {result.total_groups}")
for group in result.groups:
    print(f"  {group.group_id}: {group.service} ({group.count} alerts)")
```

## Run Demo

```bash
cd /home/jathin_s/otelapp
python3 -m alert_correlation_llm.main
```

## Project Structure

```
alert_correlation_llm/
├── .env                    # Configuration (API key, region, model)
├── agent.py                # Main orchestrator
├── main.py                 # Demo entry point
├── config/
│   └── settings.py         # LLMConfig, CorrelationConfig
├── core/
│   ├── models.py           # AlertGroup, CorrelationResult
│   ├── interfaces.py       # ILLMClient, ICorrelator, etc.
│   └── exceptions.py       # Custom exceptions
├── llm/
│   ├── bedrock_client.py   # AWS Bedrock client
│   ├── prompt_builder.py   # Builds correlation prompts
│   └── response_parser.py  # Parses LLM JSON responses
└── services/
    └── correlator.py       # Main correlation logic
```

