# Lessons Learned

## 1. Simulation Overrides Accelerate Deterministic Validation
- **Finding:** Exposing `override_steps` on `run_diagnosis()` and `POST /diagnose/{domain}/{asset}` allows repeatable, safe testing of cascading drift scenarios without mutating live infrastructure.

## 2. Dual-Repository Sanitization & SHP Buffer Hygiene
- **Finding:** Automated redaction via `scripts/sync-public.sh` prevents internal host/path leaks during fast iteration, while keeping terminal pastes compact avoids session buffer truncation.

## 3. Separating Triage From Human-Approved Execution
- **Finding:** A failing `l1_source` or `l2_replication` metric (`dev_ops_13_step_healthy == 0`) can stem from an unmounted share or a permission error. Gating execution behind a SHA-256 signed packet and an explicit human approval runner (`aiops/approve.py`) prevents blind mutations over local mount points or backup permissions.
