from typing import Literal
from pydantic import BaseModel, Field

class RetrievedEvidence(BaseModel):
    repo: str
    doc_type: str
    source_file: str
    distance: float
    excerpt: str

class DiagnosisReport(BaseModel):
    incident_id: str
    timestamp_utc: str
    domain: str
    domain_type: str
    owner: str
    asset: str
    overall_status: Literal["HEALTHY", "DRIFT_DETECTED"]
    root_cause_stage: str | None = None
    root_cause_state: str | None = None
    target_host: str | None = None
    target_path: str | None = None
    downstream_skipped_stages: list[str] = Field(default_factory=list)
    blast_radius: Literal["NONE", "LOW", "MEDIUM", "HIGH"]
    remediation_tier: Literal["TIER_0_OBSERVE", "TIER_1_GITOPS_PR", "TIER_2_OPERATOR_RUNBOOK"]
    authorized_repair_action: str
    guardrail_passed: bool
    guardrail_notes: str
    prometheus_asset_recoverable: float | None = None
    rag_evidence: list[RetrievedEvidence] = Field(default_factory=list)
    packet_path: str | None = None


class AlertmanagerAlert(BaseModel):
    status: str
    labels: dict[str, str] = Field(default_factory=dict)
    annotations: dict[str, str] = Field(default_factory=dict)
    startsAt: str | None = None
    fingerprint: str | None = None


class AlertmanagerWebhookPayload(BaseModel):
    status: str
    alerts: list[AlertmanagerAlert] = Field(default_factory=list)
    commonLabels: dict[str, str] = Field(default_factory=dict)
