"""Memex API Server — FastAPI REST API for the Memex personal knowledge wiki."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.websockets import WebSocket, WebSocketDisconnect

from .config import load_config
from .middleware.auth import verify_api_key
from .routers import (
    pages_router,
    search_router,
    graph_router,
    citations_router,
    quality_router,
    calendar_router,
    daemon_router,
    ingest_router,
    llm_router,
    index_router,
)
from .ws.handler import ws_handler

_config: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _config
    try:
        _config = load_config()
    except FileNotFoundError:
        _config = {"wiki_path": "../wiki", "port": 8080}
    yield


app = FastAPI(
    title="Memex API",
    description="REST API for the Memex personal knowledge wiki",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pages_router)
app.include_router(search_router)
app.include_router(graph_router)
app.include_router(citations_router)
app.include_router(quality_router)
app.include_router(calendar_router)
app.include_router(daemon_router)
app.include_router(ingest_router)
app.include_router(llm_router)
app.include_router(index_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "memex-api"}


@app.get("/")
async def root():
    return {
        "service": "Memex API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    client_id = ws.client and f"{ws.client.host}:{ws.client.port}"
    await ws_handler.handle_connect(ws, client_id)

    try:
        await ws.send_json({"type": "connected", "client_id": client_id})
        while True:
            data = await ws.receive_json()
            await ws_handler.handle_message(client_id, data)
    except WebSocketDisconnect:
        await ws_handler.handle_disconnect(client_id)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "internal_error",
                "message": "An unexpected error occurred",
                "details": [],
            }
        },
    )


def main():
    import uvicorn
    port = int(os.environ.get("MEMEX_API_PORT", 8080))
    uvicorn.run("memex_api.main:app", host="0.0.0.0", port=port, reload=True)


if __name__ == "__main__":
    main()