# Dev-Ops-14 Build Log

## Milestone: Guardrailed AIOps Triage & Remediation Packet Engine (2026-12-02)

- -----------------------------------------------------------------------------------
**Status:** Complete & Verified (Live Healthy Check + Simulated Drift Triage)

**Components Delivered:**
* `aiops/triage-engine/schemas.py`: Structured Pydantic contracts (`DiagnosisReport`, `SimReq`) enforcing deterministic triage output.
* `aiops/triage-engine/correlator.py`: Multi-stage asset correlator isolating root-cause stages (`e.g., l2_replication = DRIFT`) from downstream skipped stages (`l3_archive`, `l4_offsite`).
* `aiops/triage-engine/guardrails.py`: RAG evidence retriever (`query_rag_context`), blast-radius classifier, tier routing (`oTIER 0 Observe` vs. remediation tiers), and allowlist validator.
* `remediation/playbooks/packet_builder.py`: Generates signed Markdown remediation checklists in `remediation/verification/` only after guardrails pass.
* `aiops/triage-engine/main.py`: FastAPI service exposing `/ahealth` inspection and `POST /diagnose/{domain}/{asset}` with stage-override simulation support.

## Milestone: Grafana Unified Alerting & Webhook Triage Integration (2026-12-03)

- -----------------------------------------------------------------------------------

**Status:** Complete & Verified (~70-75% Overall Project Completion)
**Changes Implemented:**
* **Webhook Ingestion: ** Added `POST /webhook/alertmanager` and `POST /webhook/grafana` endpoints to `aiops/triage-engine/main.py` and `schemas.py`, filtering for `status == \"firing\"` and ignoring resolved or unlabeled alerts.
* **Cascading Deduplication:** Groups simultaneous firing alerts by `(domain, asset)` and isolates the earliest broken dependency stage (`l1_source -> l2_replication -> l3_archive`) into a single diagnosis report.
* **Persistent Systemd Service:** Deployed `dev-ops-14-aiops.service` on the jumpbox listening on port `8000` with `Restart=always`.
* **Grafana Unified Alerting Bridge:** Configured contact point `dev-ops-14-aiops-triage`, notification policy matcher `domain =~ dev-ops-.*`, and alert rule `DevOps13StepDrift` (`dev_ops_13_step_healthy == 0`).
