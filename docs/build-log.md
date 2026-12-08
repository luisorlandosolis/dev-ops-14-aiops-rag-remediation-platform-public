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

## Milestone: End-to-End Drift Alerting & SHA-256 Human-Gated Remediation (2026-12-05)

- -----------------------------------------------------------------------------------

**Status:** 100% Complete & Verified (Jumpbox 148 / Artifact INC-95BA9F64EA)

### 1. Closed-Loop Architecture Verified
* **Continuous Polling (`aiops-drift.timer`):** Runs every 60s and invokes `/usr/local/bin/aiops_drift_watch.py` with credentials loaded from `/etc/aiops-drift.env` (`0600` root:root).
* **Metric Evaluation (Prometheus):** Queries `dev_ops_13_asset_recoverable` (`1.0` healthy vs. less than `1.0` drift) and tracks state transitions in `/var/tmp/aiops_drift_state.json`.
* **Dual-Channel Notification (FIRING & RESOLVED):** Dispatches `[AIOps ALERT]` and `[AIOps RESOLVED]` emails via Gmail SMTP and POSTs Alertmanager-formatted JSON payloads to `:8000/webhook/grafana` (HTTP 200 verified).
* **RAG Triage & Guardrails (`dev-ops-14-aiops.service`):** Correlates drift, queries `chroma_db` for desired-state runbooks, validates against `TIER_2_OPERATOR_RUNBOOK` guardrails, and writes tamper-evident `INC-*.md` + `.json` SHA-256 sidecars to `remediation/verification/`.
* **Cryptographic Human Approval Gate (`aiops/approve.py`):** Verifies SHA-256 checksums, maps `(domain, asset, stage)` keys to the explicit allowlist in `remediation/playbooks/approved_commands.yaml` (`local_root_gate`), requires operator `APPROVE` confirmation, and archives signed audit logs to `remediation/executed/`.

### 2. Key Files & System Services
| Component | Path / Unit Name | Purpose | Permissions / Notes |
| --- | --- | --- | --- |
| Drift Watcher Script | `/usr/local/bin/aiops_drift_watch.py` | Polls Prometheus, tracks state transitions, sends SMTP & webhook payloads | `0755` (root:root), supports `--test` |
| SMTP & Webhook Secrets | `/etc/aiops-drift.env` | Stores SMTP_USER, SMTP_PASS (16-char App Password), ALERT_TO, WEBHOOK_URL | `0600` (root:root only -- excluded from Git) |
| State Cache | `/var/tmp/aiops_drift_state.json` | Persists last known firing boolean and metric value | Managed automatically by watcher |
| Watcher Scheduler | `aiops-drift.timer` / `aiops-drift.service` | systemd timer triggering drift check every 60s | Enabled and active |
| AIOps Triage Engine | `dev-ops-14-aiops.service` | systemd-managed Uvicorn/FastAPI service on 0.0.0.0:8000 | Replaced orphan manual Uvicorn PID 3008589 |
| Triage API & Webhook | `aiops/triage-engine/main.py` | Exposes `/health`, `/diagnose/{domain}/{asset}`, `/webhook/grafana` | Filters `status == "firing"`, ignores `recovered` |
| Approval Gate CLI | `aiops/approve.py` | Verifies `.json` SHA-256 sidecar against `.md` packet & executes allowlisted command | Supports `--dry-run`; requires typing `APPROVE` |
| Command Allowlist | `remediation/playbooks/approved_commands.yaml` | Maps (domain, asset, stage) to pre-approved `local_root_gate` commands | Enforces bounded remediation |
| Incident Queue & Archive | `remediation/verification/` & `remediation/executed/` | Holds pending `INC-*.md`/`.json` packets and post-execution audit logs | `.json` sidecar required for SHA-256 verification |

### 3. Issues Resolved & Operator Runbook
* **Gmail SMTP Auth & Secrets Formatting:** Replaced standard password auth with a 16-char Google App Password and hardened `/etc/aiops-drift.env` (`0600`) for systemd and shell sourcing.
* **Port 8000 Conflict ([Errno 98]):** Terminated orphan nohup Uvicorn PID 3008589, purged stale `/tmp/aiops-triage.log`, and restarted `dev-ops-14-aiops.service` so systemd owns port 8000 reliably.
* **State Transition Alerting (FIRING + RESOLVED):** Updated `aiops_drift_watch.py` so both cFIRING` and `RESOLVED` transitions dispatch Gmail SMTP and Alertmanager-formatted webhook POSTs.

```bash
# Check service & timer health
sudo systemctl status dev-ops-14-aiops.service aiops-drift.timer --no-pager

# Synthetic alert test
sudo bash -c 'set -a; source /etc/aiops-drift.env; set +a; /usr/local/bin/aiops_drift_watch.py --test'

# Verify SHA-256 signature & approve an incident packet
python3 aiops/approve.py --dry-run remediation/verification/<INC-PACKET>.md
python3 aiops/approve.py remediation/verification/<INC-PACKET>.md
```

## Milestone: Sunday I/O Contention Root-Cause Fix & Baseline Reconciliation (2026-12-06)

- -----------------------------------------------------------------------------------

* **Root Cause:** Simultaneous Sunday 00:00 Proxmox `vzdump` on VM 101 (WIN-REPLICA01 / <PRIVATE_IP>) and internal Windows Server Backup saturated disk I/O, stalling SMB shares and wedging Jumpbox 148 CIFS mounts in kernel D-state.
* **Desired-State Fix:** Moved VM 101 Proxmox full-VM backup (job 46d3088a-2c3f-4636-901b-7e8cc03a724c) to **Thursday 02:00** in **Snapshot mode** using QEMU Guest Agent (`gemu-ga`) Windows VSS `fsfreeze-freeze`/`fsfreeze-thaw`, decoupling it from Sunday's Windows Server Backup and Monday's 02:00 `a-to-raid-sync.sh` replication.
* **Verification:** Pruned duplicate Dec 6 CIFS storm packets, ran `a-to-raid-sync.sh` (35.11 GB transferred), and verified `proxmox` `l2_replication (148)` returned to `PASS` (with `l3_archive` and `l4_offsite` queued for Monday 04:00 `raid-to-archive-sync.sh`).

## Milestone: 100% Platform Readiness & Argo CD GitOps Integration (2026-12-07)

- ------------------------------------------------------------------------------------

**Status:** 100% Complete (24/24 Recovery Stages PASS / RECOVERABLE in Grafana)

* **Full Recovery Chain Verified (`evaluator.py`):** Monday 04:00 `raid-to-archive-sync.sh` reconciled `proxmox` `l3_archive` and `l4_offsite` to `.138` and iDrive, bringing all four resilience tiers (`l1_source`, `l2_replication`, `l3_archive`, `l4_offsite`) across both `windowsimagebackup` and `proxmox` to green in Grafana.
* **Declarative GitOps Active (Argo CD):** Wired Argo CD to reconcile desired cluster state from Git while preserving human-in-the-loop PR merge and SHA-256 `approve.py` gates for all state mutations.
* **Closed-Loop AIOps & Sanitized Mirror Complete:** End-to-end drift detection (`aiops-drift.timer`), dual-channel alerting (`FIRING`/`RESOLVED`), ChromaDB RAG triage, cryptographic packet verification, and automated public-mirror redaction (`scripts/redact.rules` + `sync-public.sh`) are live and version-controlled.
