# Lessons Learned

## 1. Simulation Overrides Accelerate Deterministic Validation
- **Finding:** Exposing `override_steps` on `run_diagnosis()` and `POST /diagnose/{domain}/{asset}` allows repeatable, safe testing of cascading drift scenarios without mutating live infrastructure.

## 2. Dual-Repository Sanitization & SHP Buffer Hygiene
- **Finding:** Automated redaction via `scripts/sync-public.sh` prevents internal host/path leaks during fast iteration, while keeping terminal pastes compact avoids session buffer truncation.

## 3. Separating Triage From Human-Approved Execution
- **Finding:** A failing `l1_source` or `l2_replication` metric (`dev_ops_13_step_healthy == 0`) can stem from an unmounted share or a permission error. Gating execution behind a SHA-256 signed packet and an explicit human approval runner (`aiops/approve.py`) prevents blind mutations over local mount points or backup permissions.

## 4. Pre-Sync CIFS Mount Guards, Systemd Port Ownership & I/O Isolation
- **CIFS Mount Safety:** Running `rsync --delete` against an unmounted CIFS share risks wiping local backup directories. Enforcing `mountpoint -q` and `findmnt -n -t cifs` pre-checks inside `approved_commands.yaml` guarantees syncs only run against live network mounts.
- **Process Ownership:** Leftover `nohup` Uvicorn processes block systemd binding on port 8000; strict `systemd` ownership eliminates port collisions.
- **Schedule Decoupling:** Separating Proxmox VM 101 snapshots (Thursday 02:00, QEMU Guest Agent VSS) from Sunday Windows Server Backup and Monday 02:00 RAID replication eliminates C-SMB and disk I/O stalls at the source.
