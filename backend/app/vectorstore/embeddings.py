"""
Embedding service.

Generates dense vector embeddings from text using a
sentence-transformers model via LangChain's HuggingFaceEmbeddings.

Design decisions:
  - The model is initialised lazily and cached as a module-level
    singleton so the heavy model load happens only once.
  - aembed_query() is used for async I/O compatibility, though
    sentence-transformers runs in a thread pool internally.
  - The embedding dimension must match what's configured in Qdrant.
    Changing the model requires re-generating all stored vectors.
"""

import asyncio
from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def _get_embeddings_model() -> HuggingFaceEmbeddings:
    """
    Return the cached HuggingFaceEmbeddings instance.

    The model is downloaded and loaded into memory on first call.
    Subsequent calls return the cached instance immediately.
    """
    settings = get_settings()
    logger.info(
        "embedding_model_loading",
        model=settings.embedding_model,
    )
    model = HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    logger.info("embedding_model_ready", model=settings.embedding_model)
    return model


class EmbeddingService:
    """
    Generates text embeddings for semantic search.

    All other parts of the application should use this service
    rather than calling the embedding model directly — this
    keeps the embedding model replaceable in one place.
    """

    async def embed(self, text: str) -> list[float]:
        """
        Generate a dense vector embedding for the given text.

        Args:
            text: The text to embed (memory content, user message, etc.)

        Returns:
            A list of floats representing the embedding vector.
            Length equals settings.embedding_dimension (384 for MiniLM).
        """
        model = _get_embeddings_model()
        # aembed_query runs the CPU-bound model in a thread pool,
        # keeping the event loop free for other async work.
        vector = await model.aembed_query(text)
        return vector

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple texts in one call.

        More efficient than calling embed() in a loop for large batches.
        """
        if not texts:
            return []
        model = _get_embeddings_model()
        vectors = await model.aembed_documents(texts)
        return vectors
