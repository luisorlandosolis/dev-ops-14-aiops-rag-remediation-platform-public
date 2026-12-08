# Platform Readiness Signals (Dev-Ops-13 & 13.5 Integration)

## Overview
Dev-Ops-14 evaluates platform readiness across **5 infrastructure domains (6 assets, 24 total L1–L4 recovery stages)** exposed via Prometheus metrics (`dev_ops_13_asset_recoverable`) and Grafana resilience panels.

## Readiness Matrix (24/24 Stages)
| Domain | Asset | L1 Source | L2 Replication | L3 Archive | L4 Offsite / Edge |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dev-ops-08-data` | `windowsimagebackup` | `l1_source` (157) | `l2_replication` (148) | `l3_archive` (138) | `l4_offsite` (138) |
| `dev-ops-08-data` | `proxmox` | `l1_source` (157) | `l2_replication` (148) | `l3_archive` (138) | `l4_offsite` (138) |
| `dev-ops-12-configuration` | `gitops_governance` | `l1_local_git_state` | `l2_remote_git_authority` | `l3_gitops_control_plane` | `l4_governance_reconciliation` |
| `dev-ops-13-5-observability` | `otel_pipeline` | `l1_otel_operator` | `l2_otel_foundation` | `l3_otel_collector` | `l4_otlp_ingress` |
| `dev-ops-15-identity` | `enterprise_sso` | `l1_directory_service` | `l2_identity_broker` | `l3_protocol_metadata` | `l4_sp_federation` |
| `weather-platform` | `weather_service` | `l1_primary_node` | `l2_secondary_node` | `l3_load_balancer` | `l4_public_edge` |

## Signal Ingestion Paths
1. **Continuous Polling (`aiops-drift.timer` -> `aiops/drift_watch.py`):** Queries Prometheus every 60 seconds, detects state transitions (`FIRING` / `RESOLVED`), dispatches Gmail SMTP + webhook notifications, and triggers `run_diagnosis()`.
2. **Push Webhooks (`POST /webhook/grafana`):** Receives Alertmanager-formatted payloads on port `8000` (`dev-ops-14-aiops.service`) for immediate triage packet generation.
