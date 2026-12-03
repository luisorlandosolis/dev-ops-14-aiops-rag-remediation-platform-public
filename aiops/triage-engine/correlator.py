import glob
import json
import os
import requests

RESULTS_DIR = "/home/orlando/dev-ops-13-platform-resilience-recovery-orchestration-platform/recovery-engine/results"
PROMETHEUS_URL = "http://<PRIVATE_IP>:9090"

def load_domain_results() -> dict[str, dict]:
    domains = {}
    for path in glob.glob(os.path.join(RESULTS_DIR, "*.json")):
        if os.path.basename(path).startswith("grafana-"):
            continue
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "domain" in data and "assets" in data:
            domains[data["domain"]] = data
    return domains

def query_prometheus_asset_metric(domain: str, asset: str) -> float | None:
    query = f'dev_ops_13_asset_recoverable{{domain="{domain}",asset="{asset}"}}'
    try:
        resp = requests.get(f"{PROMETHEUS_URL}/api/v1/query", params={"query": query}, timeout=3)
        results = resp.json().get("data", {}).get("result", [])
        if results:
            return float(results[0]["value"][1])
    except Exception:
        pass
    return None

def correlate_asset(domain_payload: dict, asset_name: str, override_steps: dict[str, str] | None = None) -> dict:
    asset = domain_payload["assets"][asset_name]
    steps = asset.get("steps", {})
    ordered_stages = sorted(steps.keys(), key=lambda s: s.split("_")[0])
    root_stage, root_info, skipped = None, {}, []
    for stage in ordered_stages:
        info = steps[stage]
        state = override_steps.get(stage, info.get("state", "UNKNOWN")) if override_steps else info.get("state", "UNKNOWN")
        if state != "PASS":
            if root_stage is None:
                root_stage = stage
                root_info = {"state": state, "host": info.get("host"), "target": info.get("target")}
            else:
                skipped.append(stage)
    return {
        "domain": domain_payload["domain"],
        "domain_type": domain_payload.get("domain_type", "unknown"),
        "owner": domain_payload.get("owner", "unknown"),
        "asset": asset_name,
        "root_stage": root_stage,
        "root_info": root_info,
        "skipped_stages": skipped,
        "prom_recoverable": query_prometheus_asset_metric(domain_payload["domain"], asset_name),
    }
