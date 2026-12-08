# Guardrailed AIOps Remediation Packet

- **Incident ID:** `INC-26FFEB0C66` | **UTC:** `2026-12-03T20:56:40.470260+00:00`
- **Domain / Owner:** `dev-ops-08-data` (`Dev-Ops-08`) | **Asset:** `windowsimagebackup`
- **Root Cause:** `l2_replication` (`DRIFT`) on `storage-node-01` (`/srv/storage/<BACKUP_SHARE>`)
- **Downstream Skipped:** `l3_archive`
- **Blast Radius / Tier:** `MEDIUM` / `TIER_2_OPERATOR_RUNBOOK`
- **Guardrail Gate:** `True` (PASSED: Read-only diagnosis and bounded human-approved action verified.)
- **Packet SHA-256:** `9bed026d8f019588c1ec7f6c2b319c918782749fc00014262d353d3b37122550`

## Authorized Remediation Action (Human Approval Required)
> **Verify /mnt/<REPLICATION_MOUNT> mount & run windowsimagebackup-sync.sh on storage-node-01**

## RAG Grounding Evidence
### Evidence #1 (`dev-ops-13` / `dev-ops-08.yaml` — dist `0.6049`)
```text
Domain Policy: dev-ops-08-data (Owner: Dev-Ops-08)
Dependency Order: l1_source -> l2_replication -> l3_archive -> l4_offsite
Asset: windowsimagebackup (Windows Image Backup Recovery Chain)
Stage: l2_replication (Role: replication)
Target Host: storage-node-01
Target Path/Provider: /srv/storage/<BACKUP_SHARE>
Authorized Repair Action: Verify /mnt/<REPLICATION_MOUNT> mount & run windowsimagebackup-sync.sh on storage-node-01
```
### Evidence #2 (`dev-ops-13` / `dev-ops-08.yaml` — dist `0.7534`)
```text
Domain Policy: dev-ops-08-data (Owner: Dev-Ops-08)
Dependency Order: l1_source -> l2_replication -> l3_archive -> l4_offsite
Asset: windowsimagebackup (Windows Image Backup Recovery Chain)
Stage: l4_offsite (Role: offsite)
Target Host: backup-node-02
Target Path/Provider: iDrive
Authorized Repair Action: Inspect idriveservice on backup-node-02 and verify cloud sync schedule
```
### Evidence #3 (`dev-ops-13` / `dev-ops-08.yaml` — dist `0.8206`)
```text
Domain Policy: dev-ops-08-data (Owner: Dev-Ops-08)
Dependency Order: l1_source -> l2_replication -> l3_archive -> l4_offsite
Asset: windowsimagebackup (Windows Image Backup Recovery Chain)
Stage: l1_source (Role: source)
Target Host: win-source-01
Target Path/Provider: <DRIVE>:\<REPLICATION_DIR>
Authorized Repair Action: Verify Windows Backup & re-run BackupReplication.ps1 on win-source-01
```
