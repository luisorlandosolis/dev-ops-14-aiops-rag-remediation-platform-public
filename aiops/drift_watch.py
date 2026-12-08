#!/usr/bin/env python3
import json, os, smtplib, sys, time, urllib.parse, urllib.request
from email.message import EmailMessage

PROM_URL = os.getenv("PROM_URL", "http://localhost:9090/api/v1/query")
QUERY = os.getenv("PROM_QUERY", "dev_ops_13_asset_recoverable")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "http://<PRIVATE_IP>:8000/webhook/grafana")
STATE_FILE = os.getenv("STATE_FILE", "/var/tmp/aiops_drift_state.json")
SMTP_HOST, SMTP_PORT = os.getenv("SMTP_HOST", "smtp.gmail.com"), int(os.getenv("SMTP_PORT", "587"))
SMTP_USER, SMTP_PASS = os.getenv("SMTP_USER", ""), os.getenv("SMTP_PASS", "")
ALERT_TO = os.getenv("ALERT_TO", SMTP_USER)

def load_state():
    if not os.path.exists(STATE_FILE):
        return {}
    try:
        raw = json.load(open(STATE_FILE, encoding="utf-8"))
        return raw.get("assets", {}) if isinstance(raw, dict) and "assets" in raw else {}
    except Exception:
        return {}

def trigger_webhook(status: str, domain: str, asset: str, val: float) -> dict:
    payload = {
        "status": status,
        "alerts": [{
            "status": status,
            "labels": {
                "alertname": f"{asset} Recoverability Drift",
                "domain": domain,
                "asset": asset,
            },
            "annotations": {
                "summary": f"{domain}/{asset} status {status} (value={val})",
            },
        }],
    }
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        body = json.loads(r.read().decode("utf-8") or "{}")
        print(f"[OK] {status.upper()} webhook {domain}/{asset} HTTP {r.status} (processed={body.get('processed', 0)})")
        return body

def send_email(status: str, domain: str, asset: str, val: float, triage: dict, is_test: bool = False):
    if not SMTP_USER or not SMTP_PASS or "your-email" in SMTP_USER:
        print("[WARN] SMTP not configured; skipping email.")
        return
    tag = "RESOLVED" if status == "resolved" else "ALERT"
    reports = triage.get("reports", []) if isinstance(triage, dict) else []
    rep = reports[0] if reports else {}
    lines = [
        f"Status: {status.upper()}",
        f"Domain: {domain}",
        f"Asset: {asset}",
        f"Metric value: {val}",
        f"Webhook: {WEBHOOK_URL}",
    ]
    if rep:
        lines.extend([
            f"Incident ID: {rep.get('incident_id')}",
            f"Root Cause Stage: {rep.get('root_cause_stage')}",
            f"Blast Radius: {rep.get('blast_radius')} | Tier: {rep.get('remediation_tier')}",
            f"Authorized Action: {rep.get('authorized_repair_action')}",
            f"Packet Path: {rep.get('packet_path')}",
            "",
            "Review & Approve:",
            f"  cd /home/orlando/dev-ops-14-aiops-rag-remediation-platform && ./.venv/bin/python3 aiops/approve.py {rep.get('packet_path') or ''}".strip(),
        ])
    msg = EmailMessage()
    msg["Subject"] = f"{'[TEST] ' if is_test else ''}[AIOps {tag}] {domain}/{asset} Drift"
    msg["From"], msg["To"] = SMTP_USER, ALERT_TO
    msg.set_content("\n".join(lines) + "\n")
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASS)
        s.send_message(msg)
    print(f"[OK] {status.upper()} email sent to {ALERT_TO} for {domain}/{asset}")

def main():
    if "--test" in sys.argv:
        triage = trigger_webhook("firing", "dev-ops-08-data", "windowsimagebackup", 0.0)
        send_email("firing", "dev-ops-08-data", "windowsimagebackup", 0.0, triage, is_test=True)
        return
    url = f"{PROM_URL}?query={urllib.parse.quote(QUERY)}"
    results = json.loads(urllib.request.urlopen(url, timeout=10).read().decode("utf-8")).get("data", {}).get("result", [])
    if not results:
        print(f"[CHECK] {QUERY} -> empty result set")
        return
    assets_state = load_state()
    next_state = {}
    for item in results:
        metric = item.get("metric", {})
        domain = metric.get("domain", "").strip()
        asset = metric.get("asset", "").strip()
        if not domain or not asset:
            continue
        key = f"{domain}/{asset}"
        val = float(item["value"][1])
        prev_entry = assets_state.get(key, {})
        prev = bool(prev_entry.get("firing", False))
        fails = int(prev_entry.get("consecutive_fails", 0))
        fails = (fails + 1) if val < 1.0 else 0
        firing = (fails >= 2) if not prev else (val < 1.0)
        print(f"[CHECK] {key} -> {val} (firing={firing}, prev={prev}, fails={fails})")
        if firing and not prev:
            triage = trigger_webhook("firing", domain, asset, val)
            send_email("firing", domain, asset, val, triage)
        elif not firing and prev:
            triage = trigger_webhook("resolved", domain, asset, val)
            send_email("resolved", domain, asset, val, triage)
        next_state[key] = {"firing": firing, "value": val, "consecutive_fails": fails, "ts": time.time()}
    json.dump({"assets": next_state, "updated_ts": time.time()}, open(STATE_FILE, "w", encoding="utf-8"), indent=2)

if __name__ == "__main__":
    main()
