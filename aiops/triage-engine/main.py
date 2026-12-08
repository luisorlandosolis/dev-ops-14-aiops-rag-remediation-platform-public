from datetime import datetime, timezone
import hashlib, hmac, os, sys
sys.path.insert(0, os.path.abspath("aiops"))
sys.path.insert(0, os.path.abspath("aiops/triage-engine"))
sys.path.insert(0, os.path.abspath("remediation/playbooks"))

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import yaml
from approve import execute_packet, verify_packet
from correlator import correlate_asset, load_domain_results
from guardrails import classify_blast_radius, classify_tier, extract_authorized_action, query_rag_context, validate_guardrails
from packet_builder import write_remediation_packet
from schemas import AlertmanagerWebhookPayload, DiagnosisReport

app = FastAPI(title="Dev-Ops-14 Guardrailed AIOps Engine", version="1.0.0")

class SimReq(BaseModel):
    override_steps: dict[str, str] | None = None

class ArgoSyncWebhookPayload(BaseModel):
    app_name: str
    sync_status: str = "Synced"
    health_status: str = "Healthy"
    initiated_by: str = "argocd-ui"
    dry_run: bool = False

def run_diagnosis(domain: str, asset: str, override_steps: dict[str, str] | None = None) -> DiagnosisReport:
    domains = load_domain_results()
    if domain not in domains or asset not in domains[domain]["assets"]:
        raise HTTPException(status_code=404, detail="Domain or asset not found")
    corr = correlate_asset(domains[domain], asset, override_steps=override_steps)
    now_utc = datetime.now(timezone.utc).isoformat()
    inc_id = "INC-" + hashlib.sha256(f"{domain}:{asset}:{now_utc}".encode()).hexdigest()[:10].upper()
    if corr["root_stage"] is None:
        return DiagnosisReport(
            incident_id=inc_id, timestamp_utc=now_utc, domain=domain, domain_type=corr["domain_type"],
            owner=corr["owner"], asset=asset, overall_status="HEALTHY", blast_radius="NONE",
            remediation_tier="TIER_0_OBSERVE", authorized_repair_action="None required — all stages PASS.",
            guardrail_passed=True, guardrail_notes="PASSED: Healthy in Tier 0 observe mode.",
            prometheus_asset_recoverable=corr["prom_recoverable"],
        )
    stage = corr["root_stage"]
    evidence = query_rag_context(domain, asset, stage, top_k=3)
    action = extract_authorized_action(evidence, stage)
    passed, notes = validate_guardrails(action)
    report = DiagnosisReport(
        incident_id=inc_id, timestamp_utc=now_utc, domain=domain, domain_type=corr["domain_type"],
        owner=corr["owner"], asset=asset, overall_status="DRIFT_DETECTED", root_cause_stage=stage,
        root_cause_state=corr["root_info"]["state"], target_host=corr["root_info"]["host"],
        target_path=corr["root_info"]["target"], downstream_skipped_stages=corr["skipped_stages"],
        blast_radius=classify_blast_radius(False, len(corr["skipped_stages"])),
        remediation_tier=classify_tier(corr["domain_type"], False),
        authorized_repair_action=action, guardrail_passed=passed, guardrail_notes=notes,
        prometheus_asset_recoverable=corr["prom_recoverable"], rag_evidence=evidence,
    )
    if passed:
        report.packet_path = write_remediation_packet(report)
    return report

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/diagnose/{domain}/{asset}", response_model=DiagnosisReport)
def diagnose(domain: str, asset: str, body: SimReq | None = None):
    return run_diagnosis(domain, asset, override_steps=(body.override_steps if body else None))

@app.post("/webhook/alertmanager")
@app.post("/webhook/grafana")
def alertmanager_webhook(payload: AlertmanagerWebhookPayload):
    grouped, ignored = {}, 0
    for a in payload.alerts:
        if a.status != "firing":
            ignored += 1
            continue
        d = a.labels.get("domain") or payload.commonLabels.get("domain")
        s = a.labels.get("asset") or payload.commonLabels.get("asset")
        if not d or not s:
            ignored += 1
            continue
        grouped.setdefault((d, s), {})
        if st := a.labels.get("step"):
            grouped[(d, s)][st] = "DRIFT"
    reps = [run_diagnosis(d, s, override_steps=(st or None)) for (d, s), st in grouped.items()]
    return {"processed": len(reps), "ignored": ignored, "reports": reps}

@app.post("/webhook/argocd")
def argocd_sync_webhook(payload: ArgoSyncWebhookPayload, x_argocd_token: str | None = Header(default=None)):
    expected = os.getenv("ARGOCD_WEBHOOK_TOKEN", "").strip()
    if not expected:
        raise HTTPException(status_code=503, detail="ARGOCD_WEBHOOK_TOKEN not configured on server")
    if not x_argocd_token or not hmac.compare_digest(x_argocd_token, expected):
        raise HTTPException(status_code=401, detail="Invalid X-ArgoCD-Token")
    vdir = "remediation/verification"
    if not os.path.isdir(vdir):
        return {"status": "no_pending_incident", "app_name": payload.app_name}
    allow = yaml.safe_load(open("remediation/playbooks/approved_commands.yaml", encoding="utf-8"))
    matched = []
    for fname in sorted(os.listdir(vdir)):
        if not fname.endswith(".md"):
            continue
        md_path = os.path.join(vdir, fname)
        if not os.path.exists(md_path[:-3] + ".json"):
            continue
        rep = verify_packet(md_path)
        spec = allow.get("domains", {}).get(rep["domain"], {}).get(rep["asset"], {}).get(rep["root_cause_stage"], {})
        if payload.app_name in spec.get("argocd_apps", []):
            res = execute_packet(md_path, dry_run=payload.dry_run, approver=f"argocd:{payload.initiated_by}")
            matched.append(res)
    if not matched:
        return {"status": "no_pending_incident", "app_name": payload.app_name}
    return {"status": "dry_run_matched" if payload.dry_run else "reconciled", "app_name": payload.app_name, "results": matched}
