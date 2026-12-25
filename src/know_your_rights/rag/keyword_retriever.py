import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

STOPWORDS = {"a", "an", "the", "of", "to", "in", "or", "and", "is", "be", "by",
             "can", "when", "what", "how", "any", "such", "may", "shall", "i", "my"}


def tokenizer(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]


chunks = json.loads(Path("data/processed/chunks.json").read_text(encoding="utf-8"))
bm25 = BM25Okapi([tokenizer(c["text"]) for c in chunks])


def search(query, k=5):
    scores = bm25.get_scores(tokenizer(query))
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:k]
    return [chunks[i] for i in best if scores[i] > 0]