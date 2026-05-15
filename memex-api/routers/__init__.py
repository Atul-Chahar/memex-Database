"""Routers package."""

from .pages import router as pages_router
from .search import router as search_router
from .graph import router as graph_router
from .citations import router as citations_router
from .quality import router as quality_router
from .calendar import router as calendar_router
from .daemon import router as daemon_router
from .ingest import router as ingest_router
from .llm import router as llm_router
from .index_ import router as index_router

__all__ = [
    "pages_router",
    "search_router",
    "graph_router",
    "citations_router",
    "quality_router",
    "calendar_router",
    "daemon_router",
    "ingest_router",
    "llm_router",
    "index_router",
]