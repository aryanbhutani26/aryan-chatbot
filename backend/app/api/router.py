"""
Central API router.

All route modules are registered here and mounted under /api/v1.
Adding a new feature only requires importing its router and calling
include_router — nothing else changes.
"""

from fastapi import APIRouter

from app.api.routes.health import router as health_router
from app.core.constants import API_V1_PREFIX

api_router = APIRouter(prefix=API_V1_PREFIX)

# ── Core routes ────────────────────────────────────────────────────────────────
api_router.include_router(health_router)

# Additional routers are registered here as each phase is completed:
from app.api.routes.chat import router as chat_router
from app.api.routes.conversations import router as conversations_router
from app.api.routes.memories import router as memories_router
from app.api.routes.reflections import router as reflections_router

api_router.include_router(chat_router, prefix="/chat", tags=["chat"])
api_router.include_router(conversations_router, prefix="/conversations", tags=["conversations"])
api_router.include_router(memories_router, prefix="/memories", tags=["memories"])
api_router.include_router(reflections_router, prefix="/reflections", tags=["reflections"])

# ── Developer dashboard ───────────────────────────────────────────────────────
from app.api.routes.dashboard import router as dashboard_router

api_router.include_router(dashboard_router, prefix="/dashboard", tags=["dashboard"])
