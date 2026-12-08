# Dev-Ops-14: AIOps & RAG Remediation Platform
![Dev-Ops-14 Closed-Loop AIOps & RAG Remediation Architecture](diagrams/closed-loop-architecture.jpg)


```text
+-----------------------------------------------------------------------------------+
|                        DEV-OPS-14 CLOSED-LOOP REMEDIATION                         |
+-----------------------------------------------------------------------------------+
  [Dev-Ops-13.5 Telemetry]        [Deq-Ops-12 GitOps]         [Dev-Ops-13 Runbooks]
   Prometheus / Loki / OTel         ArgoCD Sync & Health        Recovery & Failover
              |                             |                           |
              +-----------------------------+----------------------------+
                                      |
                                      v
                   +-------------------------------------------------+
                   |        AIOps Triage & Correlation Engine        |
                   |   (Alert Ingestion -> Drift vs. Degradation)    |
                   +-------------------------------------------------+
                                 ^             |
                   RAG Context       |             | Guardrailed Action
                   (Cited Runbooks)  |             v
                   +-----------------+   +---------------------------+
                   |  Vector Corpus  |   | Policy & Approval Gates   |
                   | (12/13/13.5 MD) |   | (Bounded Playbook Scope)  |
                   +-----------------+   +---------------------------+
                                               |
                                               v
                                     +----------------------------+
                                     | Readiness Verification    |
                                     | (Known-Good State Proof)  |
                                     +---------------------------+
```
![Kubernetes](https://img.shields.io/badge/Kubernetes-Bare--VM_Cluster-326CE5?style=flat&logo=kubernetes&logoColor=white)
![ArgoCD](https://img.shields.io/badge/GitOps-ArgoCD-EF7B4D?style=flat&logo=argo&logoColor=white)
![Observability](https://img.shields.io/badge/Telemetry-OTel_%7C_Prometheus_%7C_Loki-E6522C?style=flat&logo=prometheus&logoColor=white)
![AIOps](https://img.shields.io/badge/AIOps-RAG_Remediation-10B981?style=flat)

---

## 1. Overview & Executive Summary

Modern platform engineering requires deterministic incident triage and verified recovery without allowing unvalidated LLM actions to mutate live infrastructure blindly.
**Deq-Ops-14** bridges observed state, desired state, and recovery orchestration across the platform portfolio (`control-01`, `worker-01`, `worker-02`). It ingests live alerts and readiness signals from **Dev-Ops-13.5** and **Dev-Ops-12**, retrieves cited runbook context from a curated **Retrieval-Augmented Generation (RAG)** knowledge corpus built on **Deq-Ops-13**, enforces strict safety and approval gates, and proves recovery via post-remediation readiness verification.
**Security & Sanitization Design:** All public-facing manifests and documentation are production-ready and completely free of private RFC1918 IPs, internal hostnames, and private DNS zones. Environment-specific endpoints resolve at runtime via `.env` and Kubernetes `Secret` / `ConfigMap` injection, enforced by an automated `rsync` + `sed` sanitization mirror pipeline (`scripts/sync-public.sh`).

### Architectural Design Principles

* **Grounded Reasoning (Zero Blind Execution):** Every root-cause classification must cite retrieved runbook or architecture evidence alongside live Prometheus, Loki, and ArgoCD telemetry before proposing an action.
* **Deterministic Decision Boundaries:** Configuration drift routes strictly to **Deq-Ops-12** ArgoCD reconciliation, while active service degradation routes to bounded **Dev-Ops-13 / 14** remediation playbooks.
* **Closed-Loop Readiness Proof:** A remediation workflow is never marked complete upon command execution alone—it must pass post-action telemetry (`13.5`), GitOps sync/health (`12`), and functional readiness checks.

---

## 2. Architecture & Control Flow

### Baseline Platform Signals (Phase 1 Discovery Scope)

```text
KUBERNETES CLUSTER (3 Nodes)                EXTERNAL MONITORING HOST
+-----------------------------------+      +-----------------------------------+
| [control-01] [worker-01] [worker-02]      | [Prometheus] Alert Rules & Scrape |
|   |                                | [Grafana Loki] Structured Logs    |
|   +--> [ArgoCD] (Dev-Ops-12)      | [Alertmanager] Webhook Egress     |
|   |     +- Sync & Health State    |      +-----------------------------------+
|   +--> [OTel Collectors] (13.5)   |                         |
|         +- Metrics & Trace Push --+--------------------------+
+-----------------------------------+
```
### Target AIOps & RAG Remediation Topology (Phases 1–5)

```text
[Alertmanager / ArgoCD Webhook]
              |
              v
+-------------------------------+       +-----------------------------------+
|   AIOps Triage Engine         | <---> |   RAG Knowledge Corpus            |
|   - Correlates 13.5 Telemetry |       |   - Dev-Ops-12 Desired State Docs |
|   - Classifies Drift vs Fault |       |   - Dev-Ops-13 Recovery Runbooks  |
+-------------------------------+       |   - Dev-Ops-13.5 Baseline Specs   |
              |                         +-----------------------------------+
              v
+-------------------------------+
|   Safety & Policy Guardrails  | ---> [High-Risk / Unknown -> Human Escalation]
|   - Allowlisted Playbooks     |
|   - Blast-Radius & Rate Limit |
+-------------------------------+
              | (Approved Low-Risk Action)
              v
+-------------------------------+       +-----------------------------------+
|   Remediation Executor        | ----> |   Post-Action Verification Gate   |
|   - GitOps Sync / Pod Restart |       |   - 13.5 Metrics + 12 Argo Health |
+-------------------------------+       +-----------------------------------+
```

---

## 3. Technology Stack & Infrastructure Inventory

| Layer | Technologies & Standards | Live / Target Specification |
| :---

## 3. Technology Stack & Infrastructure Inventory

| Layer | Technologies & Standards | Live / Target Specification |
| :--- | :--- | :--- |
| **Orchestration & GitOps** | `kubeadm` bare-VM cluster (`control-01`, `worker-01`, `worker-02`), ArgoCD | Reconciles desired cluster state and exposes application sync/health readiness signals (`Dev-Ops-12`). |
| **Telemetry & Alerting** | OpenTelemetry, Prometheus, Grafana Loki, Alertmanager | Provides real-time metrics, structured logs, and webhook alert triggers (`Dev-Ops-13.5`). |
| **Resilience & Runbooks** | Recovery Playbooks, Health Probes, Disaster Recovery Procedures | Supplies validated operational recovery procedures and failure playbooks (`Dev-Ops-13`). |
| **RAG Knowledge Layer** | Python Ingestion Pipeline, Chunking & Metadata Tagging, Vector Store | Indexes curated Markdown runbooks and architecture baselines with source citations (`Phase 2`). |
| **AIOps Triage Engine** | Python FastAPI / Webhook Receiver, Structured LLC Reasoning | Correlates alert payloads with retrieved runbook chunks to classify root cause (`Phase 3`). |
| **Guardrails & Verification** | Policy Allowlists, Approval Gates, Post-Remediation Health Probes | Enforces bounded execution scope and validates known-good recovery state (`Phase 4–5`). |

---

## 4. Key Capabilities & Engineering Standards

1. **Citation-Backed Triage:** Every incident diagnosis outputs structured evidence linking live alert labels to specific retrieved runbook sections.
2. **Strict Drift vs. Fault Separation:** Declarative configuration drift is delegated to ArgoCD self-heal/sync rather than imperative cluster mutations.
3. **Bounded Playbook Execution:** Automated remediation is restricted to idempotent, pre-approved recovery actions with human-in-the-loop escalation for unknown or high-blast-radius failures.
4. **Automated Secret & Topology Sanitization:** Dual-repository sync (`scripts/sync-public.sh`) strips RFC1918 IPs, internal hostnames, and private DNS zones prior to public portfolio publication.

## Architecture & Operational Milestones (100% Complete)

* **Closed-Loop Drift Detection:** Continuous Prometheus evaluation (`aiops-drift.timer`) with stateful `FIRING` and `RESOLVED` transitions across SMTP and Alertmanager-compatible webhooks.
* **Guardrailed RAG Triage:** FastAPI + ChromaDB engine correlates drift events against historical postmortems and baseline runbooks to emit bounded, `TIER_2`-validated remediation packets.
* **Cryptographic Human-in-the-Loop Gate:** Tamper-evident `INC-*.md` + `.json` SHA-256 sidecars verified by `aiops/approve.py` against an explicit command allowlist (`approved_commands.yaml`) with pre-sync mountpoint safety guards.
* **GitOps Reconciliation (Argo CD):** Declarative Kubernetes state managed via Argo CD alongside human-approved pull request and CLI execution gates.
* **Full Build & Decision Logs:** See [`docs/build-log.md`](docs/build-log.md), [`docs/decisions.md`](docs/decisions.md), [`docs/lessons-learned.md`](docs/lessons-learned.md), and [`docs/remediation/triage-workflow.md`](docs/remediation/triage-workflow.md).
| **Guardrails & Audit Gate** | `aiops/approve.py`, `approved_commands.yaml`, `remediation/verification/`, `remediation/executed/` | Verifies SHA-256 packet digests, enforces `mountpoint -q` / CIFS guards, executes allowlisted playbooks, and archives signed audit logs. |

---

## 5. Documentation & Operational Runbooks

- **Architecture & Decisions:** [`docs/architecture.md`](docs/architecture.md) | [`docs/decisions.md`](docs/decisions.md) (`ADR-001`–`ADR-004`) | [`docs/build-log.md`](docs/build-log.md) | [`docs/changelog.md`](docs/changelog.md) | [`docs/lessons-learned.md`](docs/lessons-learned.md)
- **Discovery & Baselines:** [`docs/discovery/platform-readiness-signals.md`](docs/discovery/platform-readiness-signals.md) | [`docs/discovery/resilience-13-baseline.md`](docs/discovery/resilience-13-baseline.md) | [`docs/discovery/telemetry-13.5-baseline.md`](docs/discovery/telemetry-13.5-baseline.md)
- **RAG & Guardrails:** [`docs/rag/knowledge-corpus-design.md`](docs/rag/knowledge-corpus-design.md) | [`docs/rag/ingestion-and-chunking.md`](docs/rag/ingestion-and-chunking.md) | [`docs/remediation/safety-guardrails.md`](docs/remediation/safety-guardrails.md) | [`docs/remediation/triage-workflow.md`](docs/remediation/triage-workflow.md) | [`docs/remediation/verification-gates.md`](docs/remediation/verification-gates.md)
- **Operator Runbooks:** [`docs/runbooks/drift-diagnosis.md`](docs/runbooks/drift-diagnosis.md) | [`docs/runbooks/incident-triage.md`](docs/runbooks/incident-triage.md) | [`docs/runbooks/automated-remediation-validation.md`](docs/runbooks/automated-remediation-validation.md) | [`docs/runbooks/dev-ops-08-baseline-reconciliation.md`](docs/runbooks/dev-ops-08-baseline-reconciliation.md)

---

## 6. Live Production Evidence (`screenshots/`)

- `screenshots/grafana-24-24-readiness.png` — Grafana L1–L4 recovery matrix (`24/24 PASS` across all 5 domains)
- `screenshots/argocd-policy-sync.png` — Argo CD `aiops-remediation-platform` application topology (`Synced` / `Healthy`)
- `screenshots/sha256-remediation-audit.png` — CLI `approve.py` SHA-256 verification and `remediation/executed/` audit record
