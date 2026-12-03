# Architecture Decision Records (ADRs)

## ADR-001: Root-Cause Stage Isolation Over Downstream Skip Noise
- **Context:** Asset pipelines (such as `dev-ops-08-data` / `windowsimagebackup`) propagate `SKIP` statuses to downstream stages (`l3_archive`, `l4_offsite`) when an upstream stage drifts (`l2_replication = DRIFT`).
- **Decision:** The correlator isolates the first failing/drifting stage as the single root cause and counts downstream skipped stages strictly for blast-radius scoping.

## ADR-002: Guardrail-Gated Remediation Packets
- **Context:** LLM-assisted triage must never execute or emit actionable runbooks without policy validation.
- **Decision:** `write_remediation_packet()` is strictly gated behind `guardrail_passed == True`, producing an traceable, incident-ID-keyed Markdown verification checklist.
