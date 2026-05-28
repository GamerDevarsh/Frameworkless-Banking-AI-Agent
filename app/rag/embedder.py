"""
Purpose:
    Generate embeddings for retrieval.

Flow:
    Text chunks -> SentenceTransformer embeddings. If the package/model is not
    available during a quick demo, a deterministic hashing fallback keeps the
    system runnable and clearly logs the limitation.

OOP note:
    Embedder is a class because model loading is expensive state. Reusing one
    object avoids reloading the embedding model for every query.
"""

import hashlib
from typing import Iterable

import numpy as np

from app.config import get_settings
from app.observability.logger import get_logger


class Embedder:
    """Wrapper around sentence-transformers with a local deterministic fallback."""

    def __init__(self) -> None:
        # Logger helps us record if model loading fails.
        self.logger = get_logger(__name__)

        # model starts as None. If SentenceTransformer loads successfully, this
        # becomes the embedding model object.
        self.model = None
        try:
            from sentence_transformers import SentenceTransformer

            # This may download/load the embedding model on first run.
            self.model = SentenceTransformer(get_settings().embedding_model)
        except Exception as exc:  # pragma: no cover - demo resilience path
            # If the model cannot load, the app still works with hash embeddings.
            self.logger.warning("embedding_model_fallback", extra={"extra": {"error": str(exc)}})

    def encode(self, texts: Iterable[str]) -> np.ndarray:
        """Convert text strings into numeric vectors."""

        text_list = list(texts)
        if self.model is not None:
            # normalize_embeddings=True makes cosine-like similarity work well
            # with FAISS inner product search.
            return np.asarray(self.model.encode(text_list, normalize_embeddings=True), dtype="float32")

        # Fallback path for environments where sentence-transformers cannot run.
        return np.asarray([self._hash_embedding(text) for text in text_list], dtype="float32")

    def _hash_embedding(self, text: str, dimensions: int = 384) -> np.ndarray:
        """Create a simple deterministic vector without an ML model."""

        vector = np.zeros(dimensions, dtype="float32")
        for token in text.lower().split():
            # Hash each word to a vector position and count it.
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            vector[int(digest[:8], 16) % dimensions] += 1.0

        # Normalize so longer text does not automatically dominate shorter text.
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector
