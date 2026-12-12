import logging

from openai import OpenAI

from rag_service.core.config import get_settings

logger = logging.getLogger(__name__)


class EmbeddingService:

    def __init__(self):
        settings = get_settings()

        self.client = OpenAI(
            api_key=settings.openai_api_key,
        )

        self.model = settings.embedding_model
        self.dimensions = settings.embedding_dimensions

    def generate_embedding(self, text: str) -> list[float]:
        """Generate an embedding for a single text."""

        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        embeddings = self.generate_embeddings([text])

        return embeddings[0]

    def generate_embeddings(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate embeddings for multiple texts in one API request."""

        if not texts:
            return []

        if any(not text or not text.strip() for text in texts):
            raise ValueError("All texts must be non-empty")

        response = self.client.embeddings.create(
            model=self.model,
            input=texts,
            dimensions=self.dimensions,
        )

        embeddings = [
            item.embedding
            for item in sorted(response.data, key=lambda item: item.index)
        ]

        if len(embeddings) != len(texts):
            raise RuntimeError("Embedding response count does not match input count")

        if any(len(embedding) != self.dimensions for embedding in embeddings):
            raise RuntimeError("Unexpected embedding dimensions returned")

        logger.info(
            "Batch embeddings generated successfully | "
            "model=%s text_count=%s dimensions=%s",
            self.model,
            len(embeddings),
            self.dimensions,
        )

        return embeddings
