"""
Purpose:
    Split banking documents into retrievable chunks.

Flow:
    Text files in data/banking_policies -> DocumentChunk objects -> embeddings.

OOP note:
    TextChunker is a class because chunk size and overlap are configuration
    values that belong with the chunking method.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class DocumentChunk:
    """One small piece of a source document."""

    # The actual words from the policy file.
    text: str

    # The filename where this chunk came from.
    source: str

    # The chunk number inside that file.
    chunk_id: int


class TextChunker:
    """Simple word-window chunker for readable RAG implementation."""

    def __init__(self, chunk_words: int = 120, overlap_words: int = 25) -> None:
        # chunk_words controls how large each chunk is.
        self.chunk_words = chunk_words

        # overlap_words repeats some words between chunks so context is not cut
        # too sharply at boundaries.
        self.overlap_words = overlap_words

    def chunk_file(self, path: Path) -> List[DocumentChunk]:
        """Read a text file and split it into overlapping chunks."""

        # split() turns the text into a list of words.
        words = path.read_text(encoding="utf-8").split()
        chunks: List[DocumentChunk] = []
        start = 0
        chunk_id = 0

        # Move a sliding window over the word list.
        while start < len(words):
            end = min(start + self.chunk_words, len(words))
            chunks.append(DocumentChunk(" ".join(words[start:end]), path.name, chunk_id))
            chunk_id += 1

            # Move forward, but keep overlap_words from the previous chunk.
            start = end - self.overlap_words
            if start < 0 or end == len(words):
                break
        return chunks
