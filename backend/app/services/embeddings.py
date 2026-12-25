from functools import cached_property
from app.config import settings


class LocalEmbeddingService:
    """Generate vectors locally; no embedding API is called."""

    @cached_property
    def model(self):
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer(settings.embedding_model)

    def encode(self, texts: list[str], *, kind: str = "passage") -> list[list[float]]:
        if kind not in {"passage", "query"}:
            raise ValueError("kind must be 'passage' or 'query'")
        prefixed = [text if text.startswith(f"{kind}: ") else f"{kind}: {text}" for text in texts]
        vectors = self.model.encode(prefixed, normalize_embeddings=True)
        return vectors.tolist()
