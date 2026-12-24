import json 
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

#Loading the chunks
chunks = json.loads(Path("data/processed/chunks.json").read_text(encoding="utf-8"))

#Turn text into vectors.

model = SentenceTransformer("intfloat/multilingual-e5-small")
vectors = model.encode(
    ["passage: "+c["text"] for c in chunks],
    normalize_embeddings=True,
    show_progress_bar=True
)

#Store them into chromedb
db = chromadb.PersistentClient(path="data/vector_Store")
collection = db.get_or_create_collection(
    "indian_law", metadata={"hnsw:space": "cosine"}
)

collection.upsert(
    ids=[f"{c['act']}-{i}" for i, c in enumerate(chunks)],
    documents=[c["text"] for c in chunks],
    embeddings=vectors.tolist(),
    metadatas=[{"act": c["act"], "section": c["section"], "page": c["page"]} for c in chunks],
)

#testing
question = "When can police arrest without a warrant?"
query = model.encode("query: " + question, normalize_embeddings=True)
result = collection.query(query_embeddings=[query.tolist()], n_results=3)

for meta, doc in zip(result["metadatas"][0], result["documents"][0]):
    print(f"\nSection {meta['section']} (page {meta['page']})")
    print(doc[:300])