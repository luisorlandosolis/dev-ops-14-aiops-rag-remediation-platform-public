from datetime import datetime, timezone
import hashlib, os, sys
sys.path.insert(0, os.path.abspath("aiops/triage-engine"))
sys.path.insert(0, os.path.abspath("remediation/playbooks"))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from correlator import correlate_asset, load_domain_results
from guardrails import classify_blast_radius, classify_tier, extract_authorized_action, query_rag_context, validate_guardrails
from packet_builder import write_remediation_packet
from schemas import AlertmanagerWebhookPayload, DiagnosisReport

app = FastAPI(title="Dev-Ops-14 Guardrailed AIOps Engine", version="1.0.0")

class SimReq(BaseModel):
    override_steps: dict[str, str] | None = None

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

if __name__ == "__main__":
    print("=== 1. LIVE CHECK: HEALTHY ===")
    print(run_diagnosis("dev-ops-08-data", "windowsimagebackup").model_dump_json(indent=2))
    print("\n=== 2. SIMULATED DRIFT: l2_replication=DRIFT ===")
    print(run_diagnosis("dev-ops-08-data", "windowsimagebackup", {"l2_replication": "DRIFT", "l3_archive": "SKIP", "l4_offsite": "SKIP"}).model_dump_json(indent=2))
