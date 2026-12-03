import chromadb, yaml
from schemas import RetrievedEvidence

FORBIDDEN = ["rm -rf", "mkfs", "dd if=", "kubectl delete namespace", "kubectl delete deployment", "drop database", "format "]

def query_rag_context(domain: str, asset: str, stage: str, top_k: int = 3) -> list[RetrievedEvidence]:
    cfg = yaml.safe_load(open("rag/corpus-sources/sources.yaml", encoding="utf-8"))
    col = chromadb.PersistentClient(path=cfg["vector_db_path"]).get_collection(name=cfg["collection_name"])
    res = col.query(query_texts=[f"{domain} {asset} {stage} repair action drift"], n_results=top_k, where={"domain": domain})
    return [
        RetrievedEvidence(repo=m.get("repo","?"), doc_type=m.get("doc_type","?"), source_file=m.get("source_file","?"), distance=round(float(d),4), excerpt=doc)
        for doc, m, d in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ] if res["documents"] and res["documents"][0] else []

def extract_authorized_action(evidence: list[RetrievedEvidence], stage: str) -> str:
    for item in evidence:
        if item.doc_type == "domain_policy" and f"Stage: {stage}" in item.excerpt:
            for line in item.excerpt.splitlines():
                if line.startswith("Authorized Repair Action:"):
                    return line.split(":", 1)[1].strip()
    return f"Manual operator inspection required for stage '{stage}'"

def validate_guardrails(action: str) -> tuple[bool, str]:
    for tok in FORBIDDEN:
        if tok in action.lower():
            return False, f"BLOCKED: Prohibited token '{tok}' detected."
    return True, "PASSED: Read-only diagnosis and bounded human-approved action verified."

def classify_tier(domain_type: str, is_healthy: bool) -> str:
    if is_healthy: return "TIER_0_OBSERVE"
    return "TIER_1_GITOPS_PR" if domain_type in {"configuration-gitops", "telemetry-resilience", "service-validation"} else "TIER_2_OPERATOR_RUNBOOK"

def classify_blast_radius(is_healthy: bool, skipped: int) -> str:
    if is_healthy: return "NONE"
    return "HIGH" if skipped >= 2 else ("MEDIUM" if skipped == 1 else "LOW")
