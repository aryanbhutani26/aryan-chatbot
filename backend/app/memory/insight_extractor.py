import json
import logging
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader

logger = logging.getLogger(__name__)


class InsightExtractor:
    """Parses structured reflection output into sections."""

    @staticmethod
    def parse_reflection(raw_reflection: str) -> dict[str, Any]:
        """
        Parse the 3-section reflection output into structured data.

        Returns:
            {
                "emotional_patterns": ["...", "..."],
                "actionable_insights": ["...", "..."],
                "summary": "..."
            }
        """
        sections = {"emotional_patterns": [], "actionable_insights": [], "summary": ""}

        if not raw_reflection:
            return sections

        parts = raw_reflection.split("---")

        for part in parts:
            part = part.strip()
            lower = part.lower()

            if "emotional patterns" in lower:
                lines = [
                    l.strip().lstrip("-").strip()
                    for l in part.split("\n")
                    if l.strip().startswith("-") and l.strip().lstrip("-").strip()
                ]
                sections["emotional_patterns"] = lines

            elif "actionable insights" in lower:
                lines = [
                    l.strip().lstrip("→").strip()
                    for l in part.split("\n")
                    if l.strip().startswith("→") and l.strip().lstrip("→").strip()
                ]
                sections["actionable_insights"] = lines

            elif "summary" in lower:
                summary_lines = []
                in_summary = False
                for line in part.split("\n"):
                    if "summary" in line.lower() and "#" in line:
                        in_summary = True
                        continue
                    if in_summary and line.strip():
                        summary_lines.append(line.strip())
                sections["summary"] = " ".join(summary_lines)

        return sections
