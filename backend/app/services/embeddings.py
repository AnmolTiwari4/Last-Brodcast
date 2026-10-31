from functools import cached_property
from app.config import settings


class LocalEmbeddingService:
    """Generate vectors locally; no embedding API is called."""

    @cached_property
    def model(self):
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer(settings.embedding_model)

    def encode(self, texts: list[str]) -> list[list[float]]:
        vectors = self.model.encode(texts, normalize_embeddings=True)
        return vectors.tolist()
