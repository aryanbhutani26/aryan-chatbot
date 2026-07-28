"""
Response safety service.

Validates assistant output before returning to the user.
Checks for:
  - Off-character responses (too formal, too robotic)
  - Empty or malformed responses
  - Responses that don't match detected emotional context
"""

import logging
import re

logger = logging.getLogger(__name__)

# Patterns that indicate off-character output
ROBOTIC_PATTERNS = [
    re.compile(r"\b(as an ai|as a language model|i am an ai)\b", re.IGNORECASE),
    re.compile(r"\b(i cannot|i can't|i am unable)\b.*\b(personal|emotion|feel)\b", re.IGNORECASE),
    re.compile(r"\bI'm here to assist you with\b", re.IGNORECASE),
]

# Patterns that indicate overly formal tone
FORMAL_PATTERNS = [
    re.compile(r"\b(dear\s+(sir|madam|user|customer))\b", re.IGNORECASE),
    re.compile(r"\b(yours\s+sincerely|best\s+regards)\b", re.IGNORECASE),
    re.compile(r"\b(pursuant\s+to|in\s+accordance\s+with)\b", re.IGNORECASE),
]


class ResponseValidator:
    """Validates assistant responses before returning to the user."""

    @staticmethod
    def validate(response: str, detected_emotion: str | None = None) -> tuple[bool, list[str]]:
        """
        Validate a response. Returns (is_valid, list_of_issues).
        
        A response is "invalid" if it should be regenerated.
        Most issues are logged as warnings but the response is still returned.
        """
        issues = []

        if not response or not response.strip():
            issues.append("empty_response")
            return False, issues

        # Check for robotic/AI language
        for pattern in ROBOTIC_PATTERNS:
            if pattern.search(response):
                issues.append("robotic_language_detected")
                logger.warning(f"Robotic pattern detected: {pattern.pattern[:50]}")
                break

        # Check for overly formal tone
        for pattern in FORMAL_PATTERNS:
            if pattern.search(response):
                issues.append("overly_formal_tone")
                logger.warning(f"Formal pattern detected: {pattern.pattern[:50]}")
                break

        # Check minimum length (Papa wouldn't reply with just "ok" or ".")
        stripped = response.strip()
        if len(stripped) < 5 and stripped.lower() not in ("haan", "ok", "theek", "acha", "nahi", "ji"):
            issues.append("response_too_short")

        # Check for excessive emoji (Papa uses emoji sparingly)
        emoji_count = len(re.findall(r"[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF]", response))
        if emoji_count > 3:
            issues.append("excessive_emoji")

        # Response is valid if no critical issues
        critical = {"empty_response", "robotic_language_detected"}
        is_valid = not bool(critical & set(issues))

        return is_valid, issues
