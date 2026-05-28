"""
Purpose:
    Store and search document embeddings with FAISS.

Flow:
    Ingest chunks -> build index -> query vector -> ranked chunks with scores.

OOP note:
    VectorStore is a class because index and metadata must stay synchronized.
    Encapsulation prevents callers from accidentally changing one without the other.
"""

import json
from pathlib import Path
from typing import Dict, List

import faiss
import numpy as np

from app.config import get_settings
from app.rag.chunker import DocumentChunk


class VectorStore:
    """Small FAISS-backed vector store for local enterprise RAG demos."""

    def __init__(self) -> None:
        # settings contains paths for index and metadata files.
        self.settings = get_settings()

        # self.index will hold the FAISS index object after load/build.
        self.index = None

        # metadata stores text/source info for each vector in the same order.
        self.metadata: List[Dict[str, object]] = []

    def build(self, chunks: List[DocumentChunk], embeddings: np.ndarray) -> None:
        """Build and save a FAISS index from document chunks."""

        # embeddings.shape[1] is the vector size, for example 384 dimensions.
        dimension = embeddings.shape[1]

        # IndexFlatIP performs inner-product similarity search.
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings)

        # Save metadata next to the vectors so search results can show citations.
        self.metadata = [{"text": c.text, "source": c.source, "chunk_id": c.chunk_id} for c in chunks]
        faiss.write_index(self.index, str(self.settings.vector_index_path))
        self.settings.vector_metadata_path.write_text(json.dumps(self.metadata, indent=2), encoding="utf-8")

    def load(self) -> bool:
        """Load an existing FAISS index from disk if present."""

        if not self.settings.vector_index_path.exists() or not self.settings.vector_metadata_path.exists():
            return False
        self.index = faiss.read_index(str(self.settings.vector_index_path))
        self.metadata = json.loads(self.settings.vector_metadata_path.read_text(encoding="utf-8"))
        return True

    def search(self, query_embedding: np.ndarray, top_k: int = 3) -> List[Dict[str, object]]:
        """Search for the top_k most similar chunks."""

        # Lazy-load the index if this object has not loaded it yet.
        if self.index is None:
            loaded = self.load()
            if not loaded:
                return []

        # FAISS returns scores and indices. indices point into self.metadata.
        scores, indices = self.index.search(query_embedding, top_k)
        results = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue
            item = dict(self.metadata[index])
            item["score"] = round(float(score), 3)
            results.append(item)
        return results
