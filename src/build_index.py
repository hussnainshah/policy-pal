import json
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

chunks = json.loads(Path("build/chunks.json").read_text())

model = SentenceTransformer("all-MiniLM-L6-v2")   # small, free, runs on your laptop
client = chromadb.PersistentClient(path="chroma_db")

try:
    client.delete_collection("policies")          # rebuild from scratch each time
except Exception:
    pass
col = client.create_collection("policies", metadata={"hnsw:space": "cosine"})

BATCH = 256
for i in range(0, len(chunks), BATCH):
    batch = chunks[i:i + BATCH]
    col.add(
        ids=[c["id"] for c in batch],
        documents=[c["text"] for c in batch],
        embeddings=model.encode([c["text"] for c in batch]).tolist(),
        metadatas=[{k: c[k] for k in ("university", "document", "page")} for c in batch],
    )
    print(f"{min(i + BATCH, len(chunks))}/{len(chunks)}")

print("Index built:", col.count(), "cards")
