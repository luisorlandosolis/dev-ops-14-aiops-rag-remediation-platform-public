# Runbook: Automated Remediation & End-to-End Validation

## Purpose
Validates the full closed-loop pipeline (`detect -> diagnose -> sign -> approve -> execute -> verify -> archive`) without disrupting production workloads.

## Validation Procedure
1. **Verify Argo CD Policy ConfigMaps (`namespace: argocd`):**
   Confirm `aiops-remediation-engine-status` and all 6 `aiops-policy-*` ConfigMaps report `Synced` and `Healthy` in the Argo CD UI (`aiops-remediation-platform`).
2. **Test `/webhook/argocd` Dry-Run Endpoint:**
   `curl -sS -X POST http://<PRIVATE_IP>:8000/webhook/argocd -H "Content-Type: application/json" -H "X-ArgoCD-Token: $ARGOCD_WEBHOOK_TOKEN" -d '{"app_name":"aiops-remediation-platform","sync_status":"Synced","health_status":"Healthy","initiated_by":"validation-check","dry_run":true}'`
3. **Refresh Dev-Ops-13 Resilience Evaluator & Confirm 24/24 Green:**
   `/home/orlando/dev-ops-14-aiops-rag-remediation-platform/.venv/bin/python3 /home/orlando/dev-ops-13-platform-resilience-recovery-orchestration-platform/recovery-engine/evaluator.py`
