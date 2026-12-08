# Observability & Telemetry Baseline (Dev-Ops-13.5)

## Overview
Dev-Ops-13.5 provides the unified metrics, logs, and traces pipeline (`dev-ops-13-5-observability` / `otel_pipeline`) that grounds AIOps triage in real-time telemetry.

## Monitored Telemetry Stages
1. **`l1_otel_operator` (`dops10-k8s-control-01`):** OpenTelemetry Operator lifecycle and CRD reconciliation health.
2. **`l2_otel_foundation` (`dops10-k8s-control-01`):** Core collector RBAC, service accounts, and cluster telemetry prerequisites.
3. **`l3_otel_collector` (`dops10-k8s-control-01`):** OpenTelemetry Collector deployment/daemonset pipeline health and export queues.
4. **`l4_otlp_ingress` (`<PRIVATE_IP>`):** External OTLP ingestion endpoint availability and TLS/routing readiness.

## Integration with AIOps Triage
* **Prometheus Metrics:** Scraped every 15–60s and queried by `aiops/drift_watch.py` to detect stage degradation.
* **Grafana Alerting:** Routes threshold breaches directly to `http://<PRIVATE_IP>:8000/webhook/grafana` with structured labels (`domain`, `asset`, `stage`, `severity`) for deterministic RAG lookup.
