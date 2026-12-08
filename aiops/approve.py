import argparse, hashlib, json, os, re, shutil, subprocess, sys, time
from datetime import datetime, timezone
import yaml

def verify_packet(md_path: str) -> dict:
    json_path = md_path[:-3] + ".json"
    if not os.path.exists(json_path):
        raise ValueError(f"Missing tamper-evident sidecar: {json_path}")
    md_text = open(md_path, encoding="utf-8").read()
    m = re.search(r'\*\*Packet SHA-256:\*\*\s*`([0-9a-f]{64})`', md_text)
    if not m:
        raise ValueError("Packet SHA-256 stamp missing from markdown packet")
    raw_json = open(json_path, encoding="utf-8").read()
    compact_json = json.dumps(json.loads(raw_json), separators=(",", ":"))
    actual = hashlib.sha256(compact_json.encode("utf-8")).hexdigest()
    if actual != m.group(1):
        raise ValueError(f"TAMPER ALERT: SHA-256 mismatch ({actual} != {m.group(1)})")
    return json.loads(raw_json)

def run_argocd_sync(spec: dict) -> tuple[int, str]:
    ns = spec.get("argocd_namespace", "argocd")
    apps = spec.get("argocd_apps", [])
    logs = []
    patch_payload = json.dumps({"operation": {"sync": {"prune": False}}})
    for app in apps:
        print(f"[ARGOCD] Triggering sync for Application '{app}' in namespace '{ns}'...")
        res = subprocess.run(["kubectl", "patch", "application", app, "-n", ns, "--type", "merge", "-p", patch_payload], capture_output=True, text=True)
        if res.returncode != 0:
            msg = f"Failed to patch {app}: {res.stderr.strip()}"
            print(f"[ARGOCD ERROR] {msg}")
            return res.returncode, msg
        deadline = time.time() + 60
        synced_healthy, last_status = False, "Unknown/Unknown"
        while time.time() < deadline:
            chk = subprocess.run(["kubectl", "get", "application", app, "-n", ns, "-o", "jsonpath={.status.sync.status}/{.status.health.status}"], capture_output=True, text=True)
            last_status = chk.stdout.strip() or "Pending"
            if last_status == "Synced/Healthy":
                synced_healthy = True
                break
            time.sleep(3)
        logs.append(f"{app}: {last_status}")
        print(f"[ARGOCD] {app} -> {last_status}")
        if not synced_healthy:
            return 1, "; ".join(logs)
    return 0, "; ".join(logs)

def run_k8s_job(spec: dict, incident_id: str) -> tuple[int, str]:
    ns = spec.get("namespace", "default")
    prefix = spec.get("Job_prefix", spec.get("job_prefix", "aiops-remediation"))
    job_name = f"{prefix}-{incident_id.lower().replace('inc-', '')}"[:63]
    manifest = {
        "apiVersion": "batch/v1", "kind": "Job",
        "metadata": {"name": job_name, "namespace": ns, "labels": {"app.kubernetes.io/managed-by": "dev-ops-14-aiops", "incident-id": incident_id}},
        "spec": {"backoffLimit": 0, "ttlSecondsAfterFinished": 300, "template": {"spec": {"restartPolicy": "Never", "containers": [{"name": "remediate", "image": spec["image"], "command": spec["command"]}]}}},
    }
    print(f"[K8S JOB] Dispatching bounded Job '{job_name}' in namespace '{ns}'...")
    apply_res = subprocess.run(["kubectl", "apply", "-f", "-"], input=json.dumps(manifest), capture_output=True, text=True)
    if apply_res.returncode != 0:
        msg = f"Job apply failed: {apply_res.stderr.strip()}"
        print(f"[K8S JOB ERROR] {msg}")
        return apply_res.returncode, msg
    wait_res = subprocess.run(["kubectl", "wait", f"job/{job_name}", "-n", ns, "--for=condition=complete", "--timeout=60s"], capture_output=True, text=True)
    pod_logs = subprocess.run(["kubectl", "logs", f"job/{job_name}", "-n", ns], capture_output=True, text=True)
    output_snippet = (pod_logs.stdout or pod_logs.stderr or "").strip()
    if output_snippet:
        print(f"[K8S JOB OUTPUT]\n{output_snippet}")
    return wait_res.returncode, f"job={job_name} rc={wait_res.returncode} output={output_snippet[:200]}"

def run_post_verification(allow: dict, domain: str, asset: str) -> str:
    pv = allow.get("post_verify")
    if not pv:
        return "Post-verification not configured."
    eval_dir = pv["evaluator_dir"]
    py_bin = pv.get("python_bin", sys.executable)
    script = pv.get("script", "evaluator.py")
    print(f"[POST-VERIFY] Running Dev-Ops-13 recovery evaluator ({script})...")
    res = subprocess.run([py_bin, script], cwd=eval_dir, capture_output=True, text=True)
    if res.returncode != 0:
        return f"Evaluator failed (rc={res.returncode}): {res.stderr.strip()[:200]}"
    results_dir = os.path.join(eval_dir, "results")
    for fname in os.listdir(results_dir):
        if not fname.endswith(".json") or fname.startswith("grafana-"):
            continue
        data = json.load(open(os.path.join(results_dir, fname), encoding="utf-8"))
        if data.get("domain") == domain and asset in data.get("assets", {}):
            readiness = data["assets"][asset].get("overall_readiness", "UNKNOWN")
            dom_status = data.get("overall_domain_readiness", "UNKNOWN")
            summary = f"domain={dom_status}, asset={readiness}"
            print(f"[POST-VERIFY] {domain}/{asset} -> {summary}")
            return summary
    return "Evaluator completed; domain/asset summary not found."

def execute_packet(md_path: str, dry_run: bool = False, approver: str = "cli") -> dict:
    edir = "remediation/executed"
    os.makedirs(edir, exist_ok=True)
    report = verify_packet(md_path)
    allow = yaml.safe_load(open("remediation/playbooks/approved_commands.yaml", encoding="utf-8"))
    spec = allow["domains"][report["domain"]][report["asset"]][report["root_cause_stage"]]
    mode = spec["execution_mode"]
    if dry_run:
        return {
            "status": "dry_run_verified",
            "incident_id": report["incident_id"],
            "domain": report["domain"],
            "asset": report["asset"],
            "stage": report["root_cause_stage"],
            "execution_mode": mode,
            "description": spec["description"],
            "approver": approver,
        }
    rc, exec_detail = 0, "manual_operator_acknowledged"
    if mode == "local_root_gate":
        rc = subprocess.run(["/bin/bash", "-c", spec["reconcile_command"]]).returncode
        exec_detail = f"local_root_gate rc={rc}"
    elif mode == "argocd_sync":
        rc, exec_detail = run_argocd_sync(spec)
    elif mode == "k8s_job":
        rc, exec_detail = run_k8s_job(spec, report["incident_id"])
    verify_summary = run_post_verification(allow, report["domain"], report["asset"])
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(md_path, "a", encoding="utf-8") as f:
        f.write(f"\n## Execution Audit\n- **Executed UTC:** `{ts}` | **Approver:** `{approver}` | **Mode:** `{mode}` | **Exit Code:** `{rc}`\n- **Driver Detail:** `{exec_detail}`\n- **Post-Remediation Verification (Dev-Ops-13):** `{verify_summary}`\n")
    for ext in (".md", ".json"):
        src = md_path[:-3] + ext
        if os.path.exists(src):
            shutil.move(src, os.path.join(edir, os.path.basename(src)))
    return {
        "status": "executed",
        "incident_id": report["incident_id"],
        "domain": report["domain"],
        "asset": report["asset"],
        "stage": report["root_cause_stage"],
        "execution_mode": mode,
        "rc": rc,
        "driver_detail": exec_detail,
        "post_verify": verify_summary,
        "approver": approver,
    }

def main():
    ap = argparse.ArgumentParser(description="Cryptographic AIOps Remediation Approval Gate")
    ap.add_argument("packet", nargs="?", help="Path to INC-*.md packet (defaults to latest in remediation/verification)")
    ap.add_argument("--dry-run", action="store_true", help="Verify SHA-256 and print allowlisted action without executing")
    args = ap.parse_args()
    vdir = "remediation/verification"
    packets = sorted(os.path.join(vdir, f) for f in os.listdir(vdir) if f.endswith(".md"))
    if not packets and not args.packet:
        print(f"No pending incident packets found in {vdir}/")
        sys.exit(0)
    md_path = args.packet or packets[-1]
    report = verify_packet(md_path)
    allow = yaml.safe_load(open("remediation/playbooks/approved_commands.yaml", encoding="utf-8"))
    spec = allow["domains"][report["domain"]][report["asset"]][report["root_cause_stage"]]
    mode = spec["execution_mode"]
    print(f"[VERIFIED SHA-256] {os.path.basename(md_path)} -> {report['domain']} / {report['asset']} / {report['root_cause_stage']}")
    print(f"Target Host : {spec['target_host']} ({mode})")
    print(f"Action      : {spec['description']}")
    if mode == "local_root_gate":
        print(f"Command     : {spec['reconcile_command']}")
    elif mode == "argocd_sync":
        print(f"ArgoCD Apps : {', '.join(spec.get('argocd_apps', []))} (ns={spec.get('argocd_namespace', 'argocd')})")
    elif mode == "k8s_job":
        print(f"K8S Job     : {spec['job_prefix']} ({spec['image']}) -> {' '.join(spec['command'])}")
    else:
        for s in spec.get("operator_steps", []):
            print(f"  - {s}")
    if args.dry_run:
        print("[DRY-RUN] Verification passed; no command, ArgoCD sync, or Kubernetes Job executed.")
        return
    if input("Type APPROVE to execute allowlisted reconciliation: ").strip() != "APPROVE":
        print("Aborted.")
        sys.exit(1)
    res = execute_packet(md_path, dry_run=False, approver="cli")
    print(f"Archived to remediation/executed/ with rc={res['rc']} ({res['post_verify']})")

if __name__ == "__main__":
    main()
