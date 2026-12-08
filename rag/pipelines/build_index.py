import glob
import hashlib
import os
import re
import chromadb
import yaml


def chunk_markdown(text: str, max_chars: int = 1400) -> list[tuple[str, str]]:
    sections = re.split(r"(?m)^(#{1,3}\s+.+)$", text)
    chunks = []
    current_header = "Overview"
    buffer = ""

    for part in sections:
        part = part.strip()
        if not part:
            continue
        if re.match(r"^#{1,3}\s+", part):
            if buffer.strip():
                chunks.append((current_header, buffer.strip()))
                buffer = ""
            current_header = part.lstrip("#").strip()
        else:
            if len(buffer) + len(part) > max_chars and buffer.strip():
                chunks.append((current_header, buffer.strip()))
                buffer = part
            else:
                buffer = f"{buffer}\n\n{part}".strip()

    if buffer.strip():
        chunks.append((current_header, buffer.strip()))
    return chunks


def parse_domain_yaml(filepath: str, repo: str) -> list[dict]:
    with open(filepath, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    domain = data.get("domain", "unknown")
    owner = data.get("owner", repo)
    dep_order = " -> ".join(data.get("dependency_order", []))
    records = []

    for asset_name, asset_cfg in (data.get("assets") or {}).items():
        if not isinstance(asset_cfg, dict):
            continue
        for key, val in asset_cfg.items():
            if isinstance(val, dict) and "repair_action" in val:
                text = (
                    f"Domain Policy: {domain} (Owner: {owner})\n"
                    f"Dependency Order: {dep_order}\n"
                    f"Asset: {asset_name} ({asset_cfg.get('description', '')})\n"
                    f"Stage: {key} (Role: {val.get('role', '')})\n"
                    f"Target Host: {val.get('host', 'N/A')}\n"
                    f"Target Path/Provider: {val.get('path', val.get('provider', 'N/A'))}\n"
                    f"Authorized Repair Action: {val['repair_action']}"
                )
                records.append({
                    "text": text,
                    "metadata": {
                        "repo": repo,
                        "domain": domain,
                        "asset": asset_name,
                        "stage": key,
                        "doc_type": "domain_policy",
                        "source_file": os.path.basename(filepath),
                    },
                })
    return records


def main():
    with open("rag/corpus-sources/sources.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    client = chromadb.PersistentClient(path=config["vector_db_path"])
    try:
        client.delete_collection(name=config["collection_name"])
    except Exception:
        pass
    collection = client.create_collection(name=config["collection_name"])

    documents, metadatas, ids, seen_ids = [], [], [], set()

    for src in config["sources"]:
        repo = src["repo"]
        base_path = src["path"]
        default_domain = src["domain"]

        matched_files = set()
        for pattern in src["include_globs"]:
            matched_files.update(glob.glob(os.path.join(base_path, pattern), recursive=True))

        for filepath in sorted(matched_files):
            if not os.path.isfile(filepath):
                continue
            rel_name = os.path.relpath(filepath, base_path)

            if filepath.endswith(".yaml") or filepath.endswith(".yml"):
                for rec in parse_domain_yaml(filepath, repo):
                    uid = hashlib.sha256(f"{filepath}:{rec['text']}".encode()).hexdigest()[:16]
                    documents.append(rec["text"])
                    metadatas.append(rec["metadata"])
                    ids.append(uid)
            elif filepath.endswith(".md"):
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                for idx, (header, chunk_text) in enumerate(chunk_markdown(content)):
                    enriched = f"[{repo} | {rel_name} | {header}]\n{chunk_text}"
                    uid = hashlib.sha256(f"{filepath}:{idx}:{header}".encode()).hexdigest()[:16]
                    if uid in seen_ids:
                        continue
                    seen_ids.add(uid)
                    documents.append(enriched)
                    metadatas.append({
                        "repo": repo,
                        "domain": default_domain,
                        "asset": "general",
                        "stage": "general",
                        "doc_type": "markdown_doc",
                        "source_file": rel_name,
                    })
                    ids.append(uid)

    batch_size = 64
    for i in range(0, len(documents), batch_size):
        collection.add(
            documents=documents[i : i + batch_size],
            metadatas=metadatas[i : i + batch_size],
            ids=ids[i : i + batch_size],
        )

    print(f"Indexed {len(documents)} chunks into collection '{config['collection_name']}' at {config['vector_db_path']}")


if __name__ == "__main__":
    main()
