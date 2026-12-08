# Dev-Ops-08 Baseline Desired-State Reconciliation Runbook

## Operational Principle: Golden-State Snapshot Enforcement
Topology across `win-source-01` (Windows Source), `storage-node-01` (Linux Jumpbox / RAID), and `backup-node-02` (Windows Archive / iDrive) uses desired-state drift reconciliation:
- **Transient Drift:** Recover to known-good baseline via idempotent mount checks and script re-execution.
- **Recurring Drift:** Fix latent baseline flaws permanently in Git (`/etc/fstab`, scripts, credentials).

## Critical Safety Rule: `--delete` Mount Guards
Scripts in `/usr/local/bin/` use `rsync --delete`. Never run a sync script unless `mountpoint -q` passes on source and target mountpoints.

## Stage 1: Windows Source (`win-source-01`) — `l1_source`
- **Assets:** `windowsimagebackup` (`<DRIVE>:\<REPLICATION_DIR>`), `proxmox` (`Drive A`)
- **Reconciliation:** Verify `win-source-01` SMB reachability, re-run `BackupReplication.ps1` on `win-source-01`, or check Proxmox task logs and Drive A capacity.

## Stage 2: Linux RAID Replication (`storage-node-01`) — `l2_replication`
- **WindowsImageBackup:** Verify `mountpoint -q /mnt/<REPLICATION_MOUNT> || sudo mount -a`, check `/etc/cifs-credentials-proxmoxbackup` (`0600`), and run `/usr/local/bin/windowsimagebackup-sync.sh`.
- **Proxmox & Kubernetes:** Verify `mountpoint -q /mnt/source-proxmox && mountpoint -q /mnt/kubernetes || sudo mount -a`, abort if unmounted, and run `/usr/local/bin/a-to-raid-sync.sh`.

## Stage 3: Windows Archive (`backup-node-02`) — `l3_archive`
- **Target Share:** `//<PRIVATE_IP>/Archive` at `/mnt/archive` (`vers=3.1.1,hard`, `/etc/cifs-credentials`).
- **WindowsImageBackup:** Ensure `findmnt -n -t cifs /mnt/archive` passes, then run `/usr/local/bin/windowsimagebackup-archive.sh`.
- **Proxmox & RAID:** Run `/usr/local/bin/raid-to-archive-sync.sh` (enforces `flock`, `mountpoint -q`, and `findmnt`).

## Stage 4: Offsite Cloud Sync (`backup-node-02`) — `l4_offsite`
- **Provider:** iDrive (`idriveservice`) on `backup-node-02`. Check `Get-Service idriveservice` on `backup-node-02` and restart if stopped.
