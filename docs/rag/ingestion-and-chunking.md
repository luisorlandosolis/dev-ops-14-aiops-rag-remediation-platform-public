# RAG Ingestion & Chunking Pipeline

## Pipeline Implementation
* **Indexer:** `rag/pipelines/build_index.py`
* **Retriever:** `rag/pipelines/query_rag.py`
* **Vector Store:** Local persistent ChromaDB (`./chroma_db/chroma.sqlite3`) running on Jumpbox (`storage-node-01`).

## Ingestion Workflow
1. **Source Discovery:** Reads configured Markdown runbooks, ADRs, and postmortems from `rag/corpus-sources/sources.yaml`.
2. **Section-Aware Chunking:** Splits Markdown documents along structural headings (`##`, `###`) with bounded overlap so procedures, root causes, and verification commands stay intact within single chunks.
3. **Metadata Tagging:** Attaches source file path, section title, and domain tags (`dev-ops-08-data`, `dev-ops-12-configuration`, `dev-ops-13-5-observability`, `dev-ops-15-identity`, `weather-platform`) to enable filtered similarity search during `run_diagnosis()`.
