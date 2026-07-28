import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.memory.emotion_detector import EmotionDetector

logger = logging.getLogger(__name__)


async def detect_emotion(state: ConversationState) -> dict:
    """
    Detect the user's emotional state from their message and conversation history.
    Appends the detected emotion to the emotion_history arc.
    """
    user_message = state.get("user_message", "")
    conversation_history = state.get("conversation_history", [])
    previous_emotion = state.get("previous_emotion")

    if not user_message:
        return {"detected_emotion": "neutral", "emotion_history": ["neutral"]}

    llm = LLMFactory.create()
    detector = EmotionDetector(llm)

    emotion = await detector.detect(
        user_message=user_message,
        conversation_history=conversation_history,
        previous_emotion=previous_emotion,
    )

    # Append to emotion arc
    emotion_history = list(state.get("emotion_history", []))
    emotion_history.append(emotion)

    return {
        "detected_emotion": emotion,
        "emotion_history": emotion_history,
    }
