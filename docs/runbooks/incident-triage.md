# Runbook: Human-Gated Incident Triage & Approval

## Option A: CLI Operator Approval (`approve.py`)
1. **Dry-Run Verification (Checks SHA-256 Sidecar & Allowlist Lookup):**
   `./.venv/bin/python3 aiops/approve.py --dry-run remediation/verification/<INC-PACKET>.md`
2. **Approve & Execute Remediation:**
   `./.venv/bin/python3 aiops/approve.py remediation/verification/<INC-PACKET>.md`

## Option B: Argo CD UI Sync Approval (`/webhook/argocd`)
1. Open `https://argocd.example.local` and select the Argo CD Application mapped to the drifted asset (e.g., `aiops-remediation-platform`, `otel-collectors`, or `keycloak`).
2. Click **Sync** -> **Synchronize**.
3. Upon `Succeeded` sync phase, `argocd-notifications-controller` sends a signed `POST /webhook/argocd` event to FastAPI (`:8000`), which verifies the pending SHA-256 packet, executes the allowlisted playbook, and archives the audit record to `remediation/executed/`.
