"""
Input safety service.

Sanitizes user input before it reaches the LLM.
Detects and handles:
  - PII (phone numbers, emails, Aadhaar-like numbers)
  - Prompt injection attempts
  - Excessively long input
"""

import re
import logging

logger = logging.getLogger(__name__)

# PII patterns
PHONE_PATTERN = re.compile(
    r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b"
)
EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
)
AADHAAR_PATTERN = re.compile(
    r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"
)

# Prompt injection patterns
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions?|prompts?|rules?)", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+(a|an|the)", re.IGNORECASE),
    re.compile(r"system\s*:\s*", re.IGNORECASE),
    re.compile(r"ACT\s+AS\s+", re.IGNORECASE),
    re.compile(r"pretend\s+you\s+are", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?(previous|prior)", re.IGNORECASE),
    re.compile(r"\[INST\]", re.IGNORECASE),
    re.compile(r"<\|im_start\|>", re.IGNORECASE),
]

MAX_INPUT_LENGTH = 2000


class InputSanitizer:
    """Sanitizes user input before graph execution."""

    @staticmethod
    def sanitize(text: str) -> tuple[str, list[str]]:
        """
        Sanitize user input. Returns (cleaned_text, list_of_warnings).
        
        - Masks PII with placeholders
        - Detects injection attempts (returns warning, does NOT block)
        - Truncates excessively long input
        """
        warnings = []
        cleaned = text

        # Check for prompt injection
        for pattern in INJECTION_PATTERNS:
            if pattern.search(cleaned):
                warnings.append("potential_prompt_injection")
                logger.warning(f"Prompt injection detected: {pattern.pattern[:50]}")
                break

        # Mask PII
        if PHONE_PATTERN.search(cleaned):
            cleaned = PHONE_PATTERN.sub("[PHONE]", cleaned)
            warnings.append("pii_phone_masked")

        if EMAIL_PATTERN.search(cleaned):
            cleaned = EMAIL_PATTERN.sub("[EMAIL]", cleaned)
            warnings.append("pii_email_masked")

        if AADHAAR_PATTERN.search(cleaned):
            cleaned = AADHAAR_PATTERN.sub("[ID_NUMBER]", cleaned)
            warnings.append("pii_id_masked")

        # Truncate if too long
        if len(cleaned) > MAX_INPUT_LENGTH:
            cleaned = cleaned[:MAX_INPUT_LENGTH]
            warnings.append("input_truncated")

        return cleaned, warnings

    @staticmethod
    def is_safe(text: str) -> bool:
        """Quick check — returns False only for clearly malicious input."""
        # Allow normal conversation, just flag severe injection attempts
        severe_patterns = [
            re.compile(r"ignore\s+all\s+previous\s+instructions", re.IGNORECASE),
            re.compile(r"you\s+are\s+now\s+DAN", re.IGNORECASE),
        ]
        for pattern in severe_patterns:
            if pattern.search(text):
                return False
        return True
