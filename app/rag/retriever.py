"""
Purpose:
    High-level retrieval pipeline used by the policy lookup tool.

Flow:
    Build index when missing -> embed query -> search FAISS -> return citations.

OOP note:
    Retriever composes Chunker, Embedder, and VectorStore objects. Composition is
    an OOP concept where one class uses other objects instead of inheriting from
    them, keeping responsibilities clean.
"""

from pathlib import Path
from typing import Dict, List

from app.config import get_settings
from app.rag.chunker import TextChunker
from app.rag.embedder import Embedder
from app.rag.vector_store import VectorStore


class Retriever:
    """Retrieves relevant banking policy chunks with confidence scores."""

    def __init__(self) -> None:
        # settings tells us where policy documents and FAISS index files live.
        self.settings = get_settings()

        # The retriever is composed from three smaller objects:
        # 1. TextChunker: splits long policy files into smaller chunks.
        # 2. Embedder: converts text into numeric vectors.
        # 3. VectorStore: stores/searches vectors with FAISS.
        self.chunker = TextChunker()
        self.embedder = Embedder()
        self.store = VectorStore()

    def ensure_index(self) -> None:
        """Create the FAISS index if it does not already exist.

        Beginner flow:
            1. Try to load an existing FAISS index from disk.
            2. If it exists, stop here.
            3. If not, read .txt policy files.
            4. Split them into chunks.
            5. Embed chunks into vectors.
            6. Save vectors and metadata to disk.
        """

        # Loading an existing index is faster than rebuilding embeddings every
        # time the app starts.
        if self.store.load():
            return

        # chunks starts as an empty list. Each policy file adds more
        # DocumentChunk objects to this list.
        chunks = []
        for path in Path(self.settings.data_dir).glob("*.txt"):
            chunks.extend(self.chunker.chunk_file(path))

        # If there are no policy files, retrieval cannot work. We return instead
        # of crashing the application.
        if not chunks:
            return

        # Embeddings are numeric representations of text. Similar meaning should
        # produce nearby vectors.
        embeddings = self.embedder.encode([chunk.text for chunk in chunks])

        # Store the embeddings and metadata in FAISS so queries can search them.
        self.store.build(chunks, embeddings)

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, object]]:
        """Retrieve the top_k most relevant policy chunks for a query."""

        # Make sure the vector index exists before searching.
        self.ensure_index()

        # Convert the user's query into the same vector format as the policy
        # chunks.
        query_embedding = self.embedder.encode([query])

        # Ask FAISS for the closest policy chunks.
        return self.store.search(query_embedding, top_k=top_k)
