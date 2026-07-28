import logging

logger = logging.getLogger(__name__)


class MemoryScorer:
    """Applies rules to adjust importance scores of extracted memories."""

    @staticmethod
    def score(
        category: str,
        content: str,
        base_importance: int,
        confidence: float = 0.8,
    ) -> int:
        """
        Adjust the importance score based on category, content, and confidence.

        Rules:
        - Emotional and Relationship memories are boosted by +2.
        - Identity memories are boosted by +1.
        - Low confidence reduces importance.
        - Trivial statements (e.g. short, lack context) can be penalized.
        - Scores are clamped between 1 and 10.
        """
        score = base_importance

        # Confidence adjustment: low confidence reduces importance
        if confidence < 0.5:
            score -= 3
        elif confidence < 0.7:
            score -= 1

        # Boosts based on category
        if category in ("Emotional", "Relationship"):
            score += 2
        elif category == "Identity":
            score += 1

        # Penalize trivial/short content
        if len(content.split()) < 5:
            score -= 1

        # Clamp between 1 and 10
        final_score = max(1, min(10, score))

        logger.debug(
            f"Scored memory: category={category}, base={base_importance}, "
            f"confidence={confidence}, final={final_score}"
        )
        return final_score
