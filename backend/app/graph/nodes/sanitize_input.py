import logging
from app.graph.state import ConversationState
from app.safety.input_sanitizer import InputSanitizer

logger = logging.getLogger(__name__)


async def sanitize_input(state: ConversationState) -> dict:
    """
    Sanitize user input before it reaches the LLM.
    Masks PII, detects injection attempts, truncates if needed.
    """
    user_message = state.get("user_message", "")
    if not user_message:
        return {}

    sanitizer = InputSanitizer()
    cleaned, warnings = sanitizer.sanitize(user_message)

    if warnings:
        metadata = dict(state.get("metadata", {}))
        existing_warnings = list(metadata.get("input_warnings", []))
        existing_warnings.extend(warnings)
        metadata["input_warnings"] = existing_warnings
        logger.info(f"Input sanitized: {warnings}")
        return {"user_message": cleaned, "metadata": metadata}

    return {}
