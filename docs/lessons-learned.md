# Lessons Learned

## 1. Simulation Overrides Accelerate Deterministic Validation
- **Finding:** Exposing `override_steps` on `run_diagnosis()` and `POST /diagnose/{domain}/{asset}` allows repeatable, safe testing of cascading drift scenarios without mutating live infrastructure.

## 2. Dual-Repository Sanitization & SHP Buffer Hygiene
- **Finding:** Automated redaction via `scripts/sync-public.sh` prevents internal host/path leaks during fast iteration, while keeping terminal pastes compact avoids session buffer truncation.
