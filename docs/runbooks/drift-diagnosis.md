# Runbook: Drift Diagnosis & Triage Inspection

## Trigger Conditions
* `aiops-drift.timer` detects a stage regression (`1` -> `0`) in `dev_ops_13_asset_recoverable`.
* Grafana / Alertmanager dispatches a `FIRING` alert to `http://<PRIVATE_IP>:8000/webhook/grafana`.

## Diagnostic Steps
1. **Verify Triage Service & Watcher Timer:**
   `sudo systemctl status dev-ops-14-aiops.service aiops-drift.timer --no-pager`
2. **Inspect Pending Incident Packets:**
   `ls -la /home/orlando/dev-ops-14-aiops-rag-remediation-platform/remediation/verification/`
3. **Run Synthetic Drift Check (Non-Destructive):**
   `sudo bash -c 'set -a; source /etc/aiops-drift.env; set +a; /usr/local/bin/aiops_drift_watch.py --test'`
4. **Verify CIFS Mounts (For `dev-ops-08-data` Drift):**
   `findmnt -t cifs && mountpoint -q /mnt/<REPLICATION_MOUNT>`
