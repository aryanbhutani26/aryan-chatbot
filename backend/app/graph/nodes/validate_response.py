import logging
from app.graph.state import ConversationState
from app.safety.response_validator import ResponseValidator

logger = logging.getLogger(__name__)


async def validate_response(state: ConversationState) -> dict:
    """
    Validate the assistant response for tone and character consistency.
    Logs issues but does not block the response (soft validation).
    """
    assistant_response = state.get("assistant_response", "")
    detected_emotion = state.get("detected_emotion", "neutral")

    if not assistant_response:
        return {}

    validator = ResponseValidator()
    is_valid, issues = validator.validate(assistant_response, detected_emotion)

    if issues:
        metadata = dict(state.get("metadata", {}))
        metadata["response_validation_issues"] = issues
        logger.info(f"Response validation issues: {issues}")

        if not is_valid:
            # For critical issues, we could regenerate, but for now just log
            logger.warning(f"Critical response issues detected: {issues}")

        return {"metadata": metadata}

    return {}
