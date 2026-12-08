# Changelog

All notable milestones for **Dev-Ops-14 (`dev-ops-14-aiops-rag-remediation-platform`)** are recorded below.

## [1.0.0] - 2026-12-07 — 100% Platform Readiness & Bidirectional Argo CD GitOps
### Added
* **Bidirectional Argo CD Sync-to-Remediate (`/webhook/argocd`):** Token-authenticated webhook endpoint triggered by `argocd-notifications-controller` on `Succeeded` application syncs, supporting `dry_run` validation and SHA-256 packet verification.
* **Declarative GitOps Policy ConfigMaps (`gitops/policies/`):** Rendered `00-engine-status.yaml` plus 6 domain/asset policy ConfigMaps synced into `namespace: argocd` via `aiops-remediation-platform`.
* **Complete Documentation & Sanitized Public Mirror:** Populated all discovery, RAG, remediation, runbook, decision (`ADR-004`), and architecture docs with automated regex redaction (`scripts/redact.rules` + `scripts/sync-public.sh`).

### Fixed
* **Sunday Midnight I/O Contention (`dev-ops-08-data`):** Decoupled Proxmox VM 101 full-VM `vzdump` to Thursday `02:00` in snapshot mode (`qemu-ga` VSS `fsfreeze`), eliminating CIFS stalls and bringing all **24/24 L1–L4 recovery stages** across 5 domains to `PASS` in Grafana.
* **Redaction Rules Syntax:** Cleaned stray binary characters on line 18 of `scripts/redact.rules` for clean public mirror synchronization.

## [0.2.0] - 2026-12-05 — Closed-Loop Drift Alerting & SHA-256 Human-in-the-Loop Gate
### Added
* Continuous 60-second drift polling (`aiops-drift.timer` -> `aiops_drift_watch.py`) with dual-channel `FIRING` and `RESOLVED` alerts (Gmail SMTP + `:8000/webhook/grafana`).
* Tamper-evident `INC-<ID>_<domain>_<asset>.md` + `.json` SHA-256 sidecar verification in `aiops/approve.py` bound to `remediation/playbooks/approved_commands.yaml`.

## [0.1.0] - 2026-12-03 — Initial RAG Triage Engine & Corpus Scaffolding
### Added
* FastAPI triage engine (`aiops/triage-engine/main.py`), ChromaDB vector indexer (`rag/pipelines/build_index.py`), and baseline repository structure.
