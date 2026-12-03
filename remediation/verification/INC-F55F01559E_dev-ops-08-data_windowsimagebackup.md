# Guardrailed AIOps Remediation Packet

- **Incident ID:** `INC-F55F01559E` | **UTC:** `2026-12-03T01:26:28.828207+00:00`
- **Domain / Owner:** `dev-ops-08-data` (`Dev-Ops-08`) | **Asset:** `windowsimagebackup`
- **Root Cause:** `l2_replication` (`DRIFT`) on `148` (`/srv/storage/WindowsImageBackup`)
- **Downstream Skipped:** `l3_archive, l4_offsite`
- **Blast Radius / Tier:** `HIGH` / `TIER_2_OPERATOR_RUNBOOK`
- **Guardrail Gate:** `True` (PASSED: Read-only diagnosis and bounded human-approved action verified.)
- **Packet SHA-256:** `eb90f084d9658741a2387340c1ec150a73c52695e35f9a8eaedba52ccaa9ca3f`

## Authorized Remediation Action (Human Approval Required)
> **Verify /mnt/backupreplication mount & run windowsimagebackup-sync.sh on 148**

## RAG Grounding Evidence
### Evidence #1 (`dev-ops-13` / `dev-ops-08.yaml` — dist `0.6049`)
```text
Domain Policy: dev-ops-08-data (Owner: Dev-Ops-08)
Dependency Order: l1_source -> l2_replication -> l3_archive -> l4_offsite
Asset: windowsimagebackup (Windows Image Backup Recovery Chain)
Stage: l2_replication (Role: replication)
Target Host: 148
Target Path/Provider: /srv/storage/WindowsImageBackup
Authorized Repair Action: Verify /mnt/backupreplication mount & run windowsimagebackup-sync.sh on 148
```
### Evidence #2 (`dev-ops-13` / `dev-ops-08.yaml` — dist `0.7534`)
```text
Domain Policy: dev-ops-08-data (Owner: Dev-Ops-08)
Dependency Order: l1_source -> l2_replication -> l3_archive -> l4_offsite
Asset: windowsimagebackup (Windows Image Backup Recovery Chain)
Stage: l4_offsite (Role: offsite)
Target Host: 138
Target Path/Provider: iDrive
Authorized Repair Action: Inspect idriveservice on 138 and verify cloud sync schedule
```
### Evidence #3 (`dev-ops-13` / `dev-ops-08.yaml` — dist `0.8206`)
```text
Domain Policy: dev-ops-08-data (Owner: Dev-Ops-08)
Dependency Order: l1_source -> l2_replication -> l3_archive -> l4_offsite
Asset: windowsimagebackup (Windows Image Backup Recovery Chain)
Stage: l1_source (Role: source)
Target Host: 157
Target Path/Provider: F:\BackupReplication
Authorized Repair Action: Verify Windows Backup & re-run BackupReplication.ps1 on 157
```
