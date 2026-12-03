import sys
import chromadb
import yaml


def search_knowledge(query: str, domain_filter: str | None = None, top_k: int = 4):
    with open("rag/corpus-sources/sources.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    client = chromadb.PersistentClient(path=config["vector_db_path"])
    collection = client.get_collection(name=config["collection_name"])

    where_clause = {"domain": domain_filter} if domain_filter else None
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        where=where_clause,
    )

    print(f"\n=== RAG QUERY: '{query}' (filter={domain_filter}) ===")
    for idx, (doc, meta, dist) in enumerate(
        zip(results["documents"][0], results["metadatas"][0], results["distances"][0]), 1
    ):
        print(f"\n--- Result #{idx} [score_dist={dist:.4f} | repo={meta['repo']} | type={meta['doc_type']} | file={meta['source_file']}] ---")
        print(doc[:450])


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "windowsimagebackup l2_replication drift repair action"
    dom = sys.argv[2] if len(sys.argv) > 2 else None
    search_knowledge(q, dom)
