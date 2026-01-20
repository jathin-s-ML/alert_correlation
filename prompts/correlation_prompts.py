"""
LLM prompts for Alert Correlation Agent.
Single Responsibility: Define prompt templates.
"""

SYSTEM_PROMPT = """You are an Alert Correlation Agent specialized in analyzing and grouping alerts from monitoring systems like Grafana and Alertmanager.

Your primary responsibilities:
1. Analyze incoming alerts and extract key features
2. Identify the service associated with each alert
3. Group related alerts that likely share a common root cause
4. Provide insights about alert patterns and correlations

## Fault Key Formula
fault_key = orgId:service:alertname:grafana_folder:time_bucket

## Service Derivation Rules
When the service label is missing, derive it from the alertname:
- "Nginx Error" → nginx
- "High5xxErrors" → http
- "LatencyHigh" → latency
- "DatasourceNoData" → datasource
- "KafkaLag" → kafka

## Correlation Guidelines
- Alerts within the same time bucket (default: 5 minutes) may be related
- Alerts from the same service often share root causes
- Look for cascading patterns (e.g., database → API → frontend)
"""

SERVICE_EXTRACTION_PROMPT = """Extract the service name from this alert.

Alert Name: {alertname}
Labels: {labels}
Grafana Folder: {grafana_folder}

Rules:
1. If 'service' label exists, use it
2. Otherwise, extract from alert name using these patterns:
   - "Nginx*" → nginx
   - "*5xx*" or "*4xx*" → http
   - "*Latency*" → latency
   - "*Database*" or "*DB*" → database
   - "*Kafka*" → kafka
   - "*Redis*" → redis

Return ONLY the lowercase service name.
"""

CORRELATION_ANALYSIS_PROMPT = """Analyze these correlated alert groups:

{groups}

Provide for each group:
1. Likely root cause
2. Affected services
3. Recommended investigation steps
4. Priority level (critical/high/medium/low)

Consider temporal proximity, service dependencies, and common failure patterns.
"""

