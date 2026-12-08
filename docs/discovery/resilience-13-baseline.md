# Resilience Baseline (Dev-Ops-13 Recovery Engine)

## Overview
The Dev-Ops-13 Recovery Orchestration Platform (`evaluator.py`) evaluates end-to-end recoverability rather than simple job exit codes. Each monitored asset must satisfy four sequential resilience tiers (`l1` through `l4`) to score `PASS` (`1`) in Prometheus and Grafana.

## Storage & Backup Tier Architecture (`dev-ops-08-data`)
* **L1 Source (`win-source-01` / `WIN-REPLICA01`):** Active source volume and Proxmox hypervisor export state. VM 101 full-VM `vzdump` backups run Thursday at `02:00` in snapshot mode using QEMU Guest Agent (`qemu-ga`) VSS `fsfreeze-freeze`/`fsfreeze-thaw`, decoupled from Sunday `00:00` Windows Server Backup to prevent SMB/disk I/O contention.
* **L2 Replication (`storage-node-01` / Jumpbox):** Local RAID replication target (`/mnt/<REPLICATION_MOUNT>`) synchronized via `a-to-raid-sync.sh` with pre-sync `mountpoint -q` and `findmnt -n -t cifs` guards.
* **L3 Archive (`backup-node-02`):** Secondary archive host synchronized Monday at `04:00` via `raid-to-archive-sync.sh`.
* **L4 Offsite (`backup-node-02`):** Offsite cloud/encrypted replication tier completing the 3-2-1-1-0 recovery chain.

## Baseline Verification
Running `evaluator.py` refreshes all 24 recovery stage metrics; baseline readiness is confirmed at **100% (24/24 PASS)**.
