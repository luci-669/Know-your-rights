import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

def tokenizer(text):
    return re.findall(r"[a-z0-9]+",text.lower())

chunks = json.loads(Path("data/processed/chunks.json").read_text(encoding="utf-8"))
bm25 = BM25Okapi([tokenizer(c["text"]) for c in chunks])

def search(query,k=5):
    scores = bm25.get_scores(tokenizer(query))
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:k]
    return [chunks[i] for i in best if scores[i] > 0]
if __name__ == "__main__":
    for c in search("police arrest without warrant", k=3):
        print("Section", c["section"], "page", c["page"])