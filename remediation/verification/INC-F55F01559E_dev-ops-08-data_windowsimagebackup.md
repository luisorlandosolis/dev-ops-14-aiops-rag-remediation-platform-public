# Guardrailed AIOps Remediation Packet

- **Incident ID:** `INC-F55F01559E` | **UTC:** `2026-12-03T01:26:28.828207+00:00`
- **Domain / Owner:** `dev-ops-08-data` (`Dev-Ops-08`) | **Asset:** `windowsimagebackup`
- **Root Cause:** `l2_replication` (`DRIFT`) on `storage-node-01` (`/srv/storage/<BACKUP_SHARE>`)
- **Downstream Skipped:** `l3_archive, l4_offsite`
- **Blast Radius / Tier:** `HIGH` / `TIER_2_OPERATOR_RUNBOOK`
- **Guardrail Gate:** `True` (PASSED: Read-only diagnosis and bounded human-approved action verified.)
- **Packet SHA-256:** `eb90f084d9658741a2387340c1ec150a73c52695e35f9a8eaedba52ccaa9ca3f`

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
