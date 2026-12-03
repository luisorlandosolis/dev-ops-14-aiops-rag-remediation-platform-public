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
