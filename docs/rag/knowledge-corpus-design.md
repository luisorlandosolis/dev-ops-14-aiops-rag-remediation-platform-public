# RAG Knowledge Corpus Design

## Purpose
The retrieval-augmented generation (RAG) corpus (`rag/corpus-sources/sources.yaml`) supplies the FastAPI triage engine (`aiops/triage-engine/correlator.py`) with curated operational context so incident diagnoses cite verified internal runbooks and architectural decisions rather than generic model priors.

## Indexed Source Categories
* **Architecture & Decision Records:** `docs/architecture.md`, `docs/decisions.md` (ADR-001 through ADR-004), and `docs/lessons-learned.md`.
* **Operational Runbooks:** `docs/runbooks/dev-ops-08-baseline-reconciliation.md`, `docs/runbooks/drift-diagnosis.md`, `docs/runbooks/incident-triage.md`, and `docs/runbooks/automated-remediation-validation.md`.
* **Policy Metadata:** Domain, asset, and stage definitions mapped in `remediation/playbooks/approved_commands.yaml`.

## Boundary Rule
Retrieved documents inform **root-cause explanation and operator context** inside `INC-<ID>_<domain>_<asset>.md`. Executable remediation actions are never synthesized from prose—they are resolved strictly by `(domain, asset, stage)` key lookup against `approved_commands.yaml`.
