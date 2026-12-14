import sys
import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
col = chromadb.PersistentClient(path="chroma_db").get_collection("policies")


def _query(embedding, where, n):
    res = col.query(query_embeddings=embedding, n_results=n, where=where)
    return [
        {"text": d, "university": m["university"], "document": m["document"],
         "page": m["page"], "distance": dist}
        for d, m, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ]


def search(question, university=None, n=8, sh_n=0):
    """Top n passages: mostly from the chosen university, plus sh_n scholarship passages."""
    embedding = model.encode([question]).tolist()
    where = None if (not university or university == "All") else {"university": university}
    cards = _query(embedding, where, max(1, n - sh_n))
    if sh_n > 0:
        cards += _query(embedding, {"university": "Stipendium Hungaricum"}, sh_n)
    return cards


if __name__ == "__main__":
    uni = sys.argv[1]
    question = " ".join(sys.argv[2:])
    print("Q:", question, "| university:", uni, "\n")
    for r in search(question, uni):
        print(f"[{r['university']} | page {r['page']} | distance {r['distance']:.2f}]")
        print(r["text"][:300], "...\n")
