# Post-Remediation Verification Gates

## Lifecycle Gate Sequence
A remediation packet only transitions from `remediation/verification/` to `remediation/executed/` after passing four sequential gates:

1. **Gate 1 — Ingress & Schema Validation (`schemas.py` & `guardrails.py`):** Confirms valid alert payload structure, authenticated webhook header (`X-ArgoCD-Token` when triggered via Argo CD), and `TIER_2` policy compliance.
2. **Gate 2 — SHA-256 Sidecar Verification (`verify_packet()`):** Recomputes the SHA-256 digest of `INC-<ID>_<domain>_<asset>.md` and verifies an exact match against `sha256` in `INC-<ID>_<domain>_<asset>.json`.
3. **Gate 3 — Human Approval & Bounded Execution (`approve.py`):** Records operator identity (`cli:<user>` or `argocd:<user>`), executes the mapped playbook (`argocd_sync`, `k8s_job`, or bounded command), and captures `stdout`, `stderr`, and exit status.
4. **Gate 4 — Health Re-Probe & Audit Archival:** Re-evaluates target stage telemetry (`l1`–`l4`), appends execution metadata and verification results to the incident record, and moves both `.md` and `.json` artifacts to `remediation/executed/`.
