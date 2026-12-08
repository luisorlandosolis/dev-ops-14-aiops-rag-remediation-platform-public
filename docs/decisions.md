# Architecture Decision Records (ADRs)

## ADR-001: Root-Cause Stage Isolation Over Downstream Skip Noise
- **Context:** Asset pipelines (such as `dev-ops-08-data` / `windowsimagebackup`) propagate `SKIP` statuses to downstream stages (`l3_archive`, `l4_offsite`) when an upstream stage drifts (`l2_replication = DRIFT`).
- **Decision:** The correlator isolates the first failing/drifting stage as the single root cause and counts downstream skipped stages strictly for blast-radius scoping.

## ADR-002: Guardrail-Gated Remediation Packets
- **Context:** LLM-assisted triage must never execute or emit actionable runbooks without policy validation.
- **Decision:** `write_remediation_packet()` is strictly gated behind `guardrail_passed == True`, producing an traceable, incident-ID-keyed Markdown verification checklist.

## ADR-003: Cascading Alert Deduplication & Routing Isolation
- -----------------------------------------------------------------------------------
- **Context:** An upstream stage failure triggers simultaneous firing alerts across downstream stages, while Grafana also handles unrelated certificate breach alerts.
- **Decision:** Use a grafana notification policy matcher (`domain =~ dev-ops-.*`) to route only infrastructure drift to `/webhook/grafana`, and group firing alerts by `(domain, asset)` to emit one root-cause remediation packet per incident.

## ADR-004: Strict Control/Data Plane Separation & GitOps Evolution
- ------------------------------------------------------------------------------------
- **Context:** Automated remediation must never allow an LLM or RAG pipeline to generate arbitrary shell commands or mutate storage without operator sign-off.
- **Decision:** RAG proposes bounded intent that maps deterministically to version-controlled `approved_commands.yaml` entries gated by SHA-256 sidecar verification and explicit `APPROVE` confirmation in `aiops/approve.py` (`local_root_gate`).
- **GitOps Evolution (Argo CD):** When declarative resources in `kubernetes/` are managed by your Argo CD pipeline, the binary approval gate seamlessly swaps SSH `APPROVE` for a Git Pull Request merge, preserving 100% human-in-the-loop control.
