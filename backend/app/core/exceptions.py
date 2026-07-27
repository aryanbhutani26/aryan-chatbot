"""
Application-wide custom exceptions.

These allow each layer to raise meaningful errors without leaking
implementation details to the layer above.
"""


class ProjectSanjuError(Exception):
    """Base exception for all Project Sanju errors."""


class LLMUnavailableError(ProjectSanjuError):
    """Raised when the language model cannot be reached or times out."""


class VectorStoreUnavailableError(ProjectSanjuError):
    """Raised when Qdrant cannot be reached."""


class DatabaseUnavailableError(ProjectSanjuError):
    """Raised when the PostgreSQL database cannot be reached."""


class PromptNotFoundError(ProjectSanjuError):
    """Raised when a requested prompt template does not exist."""


class ConversationNotFoundError(ProjectSanjuError):
    """Raised when a conversation record cannot be found."""


class MemoryNotFoundError(ProjectSanjuError):
    """Raised when a memory record cannot be found."""
