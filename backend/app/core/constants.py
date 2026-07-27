"""
Application-wide constants.

Values that are truly invariant (not configurable) live here.
Anything that may differ between environments belongs in config.py.
"""

# Memory category values — must match the database Enum exactly
MEMORY_CATEGORIES = (
    "Identity",
    "Preference",
    "Goal",
    "Emotional",
    "Relationship",
    "Reflection",
)

# Message role values — must match the database Enum exactly
MESSAGE_ROLES = ("user", "assistant")

# Importance score bounds
IMPORTANCE_MIN = 1
IMPORTANCE_MAX = 10

# API version prefix
API_V1_PREFIX = "/api/v1"
