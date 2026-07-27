import logging
import asyncio
from sqlalchemy import text
from app.database.session import get_session_factory
from app.vectorstore.qdrant import create_qdrant_client
from app.core.config import get_settings
from app.prompts.prompt_loader import PromptLoader
from app.core.exceptions import PromptNotFoundError

logger = logging.getLogger(__name__)

async def validate_startup() -> dict[str, bool]:
    """
    Validates connections and environment on startup.
    Returns a dict with the status of each service.
    """
    settings = get_settings()
    status = {
        "database": False,
        "vectorstore": False,
        "llm": False,
        "prompts": False
    }
    
    # 1. DB
    try:
        async with get_session_factory()() as session:
            result = await session.execute(text("SELECT 1"))
            if result.scalar() == 1:
                status["database"] = True
    except Exception as exc:
        logger.error(f"Startup check failed for Database: {exc}")

    # 2. Vector Store
    try:
        client = create_qdrant_client()
        if client:
            await client.get_collections()
            status["vectorstore"] = True
            await client.close()
    except Exception as exc:
        logger.error(f"Startup check failed for Qdrant: {exc}")

    # 3. LLM Configuration
    if settings.hf_token:
        status["llm"] = True
    else:
        logger.error("HUGGINGFACE_API_KEY is missing.")
        
    # 4. Prompts
    try:
        PromptLoader.preload_all()
        sys_prompt = PromptLoader.load("system_prompt")
        status["prompts"] = True
        
        # Check for placeholder markers
        if "[FILL IN]" in sys_prompt or "[PAPA'S NAME]" in sys_prompt:
            logger.warning("System prompt contains unfilled placeholders. Please complete character profile.")
    except PromptNotFoundError as exc:
        logger.error(f"System prompt missing: {exc}")
        
    return status
