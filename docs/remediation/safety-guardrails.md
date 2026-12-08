# Remediation Safety Guardrails

## Defense-in-Depth Controls
1. **Strict Allowlist Lookup (`approved_commands.yaml`):** Neither incoming webhooks nor LLM/RAG outputs can pass arbitrary shell strings to execution. Every action resolves deterministically by `(domain, asset, stage)` against `remediation/playbooks/approved_commands.yaml` (`version: 1.1`).
2. **Cryptographic Packet Integrity (`SHA-256` Sidecars):** When `packet_builder.py` writes `remediation/verification/INC-<ID>_<domain>_<asset>.md`, it computes its SHA-256 digest and stores it in `INC-<ID>_<domain>_<asset>.json`. Any manual tampering invalidates the hash and causes `approve.py` and `/webhook/argocd` to abort immediately.
3. **Mandatory Human-in-the-Loop Gate:** Pending packets remain staged in `remediation/verification/` until explicitly approved via CLI (`aiops/approve.py <INC-ID>`) or an authenticated Argo CD UI Sync event (`POST /webhook/argocd` with `X-ArgoCD-Token`).
4. **Pre-Sync Mount & Host Safety Guards:** Storage playbooks enforce `mountpoint -q` and `findmnt -n -t cifs` checks prior to executing `rsync --delete` so unmounted network shares can never wipe local directories.
5. **Safe Dry-Run Mode:** Both `approve.py --dry-run` and `/webhook/argocd` (`"dry_run": true`) validate tokens, SHA-256 checksums, and allowlist mappings without mutating live infrastructure.
