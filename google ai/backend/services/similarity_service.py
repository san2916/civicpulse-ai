from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_THRESHOLD = 0.72
_model = None


def _fallback_embedding(text: str, dimensions: int = 512) -> np.ndarray:
    vector = np.zeros(dimensions, dtype=np.float32)
    normalized = re.sub(r"\s+", " ", text.casefold().strip())
    for index in range(max(1, len(normalized) - 2)):
        token = normalized[index : index + 3]
        bucket = int(hashlib.md5(token.encode("utf-8")).hexdigest(), 16) % dimensions
        vector[bucket] += 1
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


def _embeddings(texts: list[str]) -> tuple[np.ndarray, str]:
    global _model
    try:
        from sentence_transformers import SentenceTransformer

        if _model is None:
            _model = SentenceTransformer("all-MiniLM-L6-v2")
        vectors = _model.encode(texts, normalize_embeddings=True)
        return np.asarray(vectors, dtype=np.float32), "sentence-transformers"
    except Exception:
        return np.vstack([_fallback_embedding(text) for text in texts]), "local-vector-fallback"


def find_similar_requests(
    query: str,
    corpus: list[str],
    threshold: float = DEFAULT_THRESHOLD,
    limit: int = 10,
) -> dict[str, object]:
    texts = [query, *corpus]
    vectors, engine = _embeddings(texts)
    scores = vectors[1:] @ vectors[0]
    comparison_threshold = threshold if engine == "sentence-transformers" else min(threshold, 0.2)
    matches = [
        {"text": corpus[index], "similarity": round(float(score), 3)}
        for index, score in enumerate(scores)
        if score >= comparison_threshold
    ]
    matches.sort(key=lambda match: match["similarity"], reverse=True)
    return {
        "engine": engine,
        "threshold": comparison_threshold,
        "similar_count": len(matches),
        "matches": matches[:limit],
    }


def find_similar_from_csv(query: str, data_dir: Path, threshold: float = DEFAULT_THRESHOLD) -> dict[str, object]:
    requests = pd.read_csv(data_dir / "citizen_requests.csv", usecols=["citizen_text"])
    corpus = requests["citizen_text"].dropna().head(1_000).tolist()
    return find_similar_requests(query, corpus, threshold)
