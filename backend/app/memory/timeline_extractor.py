import json
import logging
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader

logger = logging.getLogger(__name__)


class TimelineEventExtractor:
    """Uses an LLM to extract significant life events from conversations."""

    VALID_EVENT_TYPES = {
        "milestone", "conflict", "achievement", "loss", "decision",
        "relationship_change", "goal_set", "goal_achieved",
    }

    def __init__(self, llm: BaseLLM):
        self._llm = llm

    async def extract(
        self,
        user_message: str,
        assistant_message: str | None = None,
        emotion: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Extract timeline events from a conversation turn.

        Returns a list of dicts with keys:
        event_type, title, description, person_involved, event_date, importance.
        Returns empty list if nothing significant is found or parsing fails.
        """
        system_prompt = PromptLoader.load("timeline_extraction_prompt")

        turn_content = f"User: {user_message}"
        if assistant_message:
            turn_content += f"\nAssistant: {assistant_message}"

        human_content = (
            f"{turn_content}\n\n"
            f"Detected Emotion:\n{emotion or 'neutral'}"
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_content),
        ]

        try:
            response = await self._llm.generate(messages)

            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.startswith("```"):
                clean_response = clean_response[3:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            clean_response = clean_response.strip()

            if not clean_response or clean_response == "[]":
                return []

            parsed = json.loads(clean_response)

            if not isinstance(parsed, list):
                logger.warning(f"Timeline extraction returned non-list: {type(parsed)}")
                return []

            valid_events = []
            for evt in parsed:
                if isinstance(evt, dict) and "event_type" in evt and "title" in evt:
                    event_type = str(evt["event_type"])
                    if event_type not in self.VALID_EVENT_TYPES:
                        continue
                    valid_events.append({
                        "event_type": event_type,
                        "title": str(evt["title"]),
                        "description": str(evt.get("description", "")),
                        "person_involved": evt.get("person_involved"),
                        "event_date": evt.get("event_date"),
                        "importance": int(evt.get("importance", 5)),
                        "emotion": emotion or "neutral",
                    })

            logger.debug(f"Extracted {len(valid_events)} timeline events from turn.")
            return valid_events

        except json.JSONDecodeError as exc:
            logger.error(f"Failed to parse timeline extraction JSON: {exc}")
            return []
        except Exception as exc:
            logger.error(f"Timeline extraction failed: {exc}")
            return []
