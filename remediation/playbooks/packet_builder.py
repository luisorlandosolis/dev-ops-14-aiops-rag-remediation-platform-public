import hashlib, json, os
from schemas import DiagnosisReport

def write_remediation_packet(report: DiagnosisReport, output_dir: str = "remediation/verification") -> str:
    os.makedirs(output_dir, exist_ok=True)
    canonical = json.dumps(report.model_dump(), separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    filepath = os.path.join(output_dir, f"{report.incident_id}_{report.domain}_{report.asset}.md")
    evidence = "\n".join(
        f"### Evidence #{i} (`{ev.repo}` / `{ev.source_file}` — dist `{ev.distance}`)\n```text\n{ev.excerpt}\n```"
        for i, ev in enumerate(report.rag_evidence, 1)
    )
    body = (
        f"# Guardrailed AIOps Remediation Packet\n\n"
        f"- **Incident ID:** `{report.incident_id}` | **UTC:** `{report.timestamp_utc}`\n"
        f"- **Domain / Owner:** `{report.domain}` (`{report.owner}`) | **Asset:** `{report.asset}`\n"
        f"- **Root Cause:** `{report.root_cause_stage}` (`{report.root_cause_state}`) on `{report.target_host}` (`{report.target_path}`)\n"
        f"- **Downstream Skipped:** `{', '.join(report.downstream_skipped_stages) or 'None'}`\n"
        f"- **Blast Radius / Tier:** `{report.blast_radius}` / `{report.remediation_tier}`\n"
        f"- **Guardrail Gate:** `{report.guardrail_passed}` ({report.guardrail_notes})\n"
        f"- **Packet SHA-256:** `{digest}`\n\n"
        f"## Authorized Remediation Action (Human Approval Required)\n> **{report.authorized_repair_action}**\n\n"
        f"## RAG Grounding Evidence\n{evidence}\n"
    )
    json_path = filepath[:-3] + ".json"
    open(json_path, "w", encoding="utf-8").write(json.dumps(report.model_dump(), indent=2))
    open(filepath, "w", encoding="utf-8").write(body)
    return filepath
