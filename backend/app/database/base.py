"""
SQLAlchemy declarative base.

All ORM models import Base from this module.
Keeping Base in its own file prevents circular imports
between models.py and other modules that import from both.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Shared declarative base for all Project Sanju ORM models."""
