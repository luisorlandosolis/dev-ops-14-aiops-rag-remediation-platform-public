# AiOps Triage & Remediation Packet Workflow

## 1. End-to-End Execution Pipeline

```text
[POST /diagnose/{domain}/{asset}]
              |
              v
  1. correlate_asset()     -> Isolates root cause stage & downstream skips
  2. query_rag_context()  -> Retrieves top-k cited runbook evidence
  3. extract_authorized_action() -> Maps evidence to bounded repair action
  4. validate_guardrails() -> Classifies blast radius & tier; enforces allowlist
  5. write_remediation_packet() -> Emits signed Markdown checklist if guardrails pass
```

## 2. API Endpoints
- `GET /health`: Liveness check returning `{\"status\": \"ok\"}`.
-`POST /diagnose/{domain}/{asset}`: Executes live asset triage or simulated stage drift via optional `override_steps` payload and returns a structured `DiagnosisReport`.

## 3. Live Grafana Webhook & Systemd Service

```text
[DevOps13StepDrift (dev_ops_13_step_healthy == 0)]
              |  (domain =~ dev-ops-.*)
              v
[POST /webhook/grafana (:8000)]
              |
              v
  1. Filter status == "firing"
  2. Group by (domain, asset) -> isolate earliest broken stage
  3. Query ChromaDB RAG runbooks -> write SHA-256 Markdown packet
```
## 4. Closed-Loop Detection to SHA-256 HiTL Gate

```text
[aiops-drift.timer (60s)] --> [Prometheus: dev_ops_13_asset_recoverable]
                                   |
                                   v (FIRING & RESOLVED)
                      [Gmail SMTP + POST /webhook/grafana]
                                   |
                                   v (ChromaDB RAG + TIER_2 Guardrails)
                      [remediation/verification/INC-*.md + .json]
                                   |
                                   v (SHA-256 Verification + Human APPROVE)
                      [aiops/approve.py --> remediation/executed/]
```

### Human-in-the-Loop Control: Live SSH gate vs. Future GitOps (Argo CD)

| Stage | Live Host Remediation (Current) | Future GitOps / Argo CD (Planned) |
| --- | --- | --- |
| 1. Detect & Alert | Automatic: `aiops-drift.timer` detects drift & emails operator | Automatic: Same Prometheus + SMTP alert fires |
| 2. Diagnose & Stage | Automatic: RAG engine writes signed `INC-*.md` + allowlisted fix | Automatic: Triage engine opens a Git Pull Request with declarative fix |
| 3. Execute Fix | Manual: Nothing runs until operator types `APPROVE` in `approve.py` | Manual: Nothing deploys until operator reviews & merges the PR for Argo CD |
