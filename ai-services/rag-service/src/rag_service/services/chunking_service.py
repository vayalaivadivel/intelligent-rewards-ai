import logging
from dataclasses import dataclass

import tiktoken


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TextChunk:
    chunk_index: int
    content: str
    token_count: int


class ChunkingService:

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        min_chunk_size: int = 50,
        encoding_name: str = "cl100k_base",
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero")

        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be non-negative and smaller than chunk_size"
            )

        if min_chunk_size < 1 or min_chunk_size > chunk_size:
            raise ValueError(
                "min_chunk_size must be between 1 and chunk_size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size
        self.encoding = tiktoken.get_encoding(encoding_name)

    def chunk_text(self, text: str) -> list[TextChunk]:
        if not text or not text.strip():
            return []

        tokens = self.encoding.encode(text.strip())

        if not tokens:
            return []

        chunks = []
        start = 0
        chunk_index = 0
        total_tokens = len(tokens)
        step = self.chunk_size - self.chunk_overlap

        while start < total_tokens:
            end = min(start + self.chunk_size, total_tokens)

            chunk_tokens = tokens[start:end]

            if len(chunk_tokens) < self.min_chunk_size:
                if chunks:
                    previous = chunks[-1]
                    merged_content = (
                        previous.content
                        + self.encoding.decode(chunk_tokens)
                    )

                    merged_tokens = self.encoding.encode(merged_content)

                    chunks[-1] = TextChunk(
                        chunk_index=previous.chunk_index,
                        content=merged_content,
                        token_count=len(merged_tokens),
                    )
                else:
                    chunks.append(
                        TextChunk(
                            chunk_index=chunk_index,
                            content=self.encoding.decode(chunk_tokens),
                            token_count=len(chunk_tokens),
                        )
                    )
                break

            chunks.append(
                TextChunk(
                    chunk_index=chunk_index,
                    content=self.encoding.decode(chunk_tokens),
                    token_count=len(chunk_tokens),
                )
            )

            chunk_index += 1
            start += step

        logger.info(
            "Text chunking completed | total_tokens=%d | chunks=%d",
            total_tokens,
            len(chunks),
        )

        return chunks
