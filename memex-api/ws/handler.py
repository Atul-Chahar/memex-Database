"""WebSocket event handler for real-time wiki updates."""

import json
from typing import Any


class WsHandler:
    def __init__(self):
        self.clients: dict[str, Any] = {}

    async def handle_connect(self, websocket, client_id: str):
        self.clients[client_id] = websocket

    async def handle_disconnect(self, client_id: str):
        self.clients.pop(client_id, None)

    async def handle_message(self, client_id: str, message: dict):
        msg_type = message.get("type")
        if msg_type == "auth":
            pass
        elif msg_type == "subscribe:page":
            pass
        elif msg_type == "subscribe:index":
            pass
        elif msg_type == "unsubscribe:page":
            pass
        elif msg_type == "ping":
            await self._send_to(client_id, {"type": "pong"})

    async def broadcast(self, event_type: str, payload: dict):
        for client_id, ws in list(self.clients.items()):
            try:
                await ws.send_json({"type": event_type, **payload})
            except Exception:
                self.clients.pop(client_id, None)

    async def _send_to(self, client_id: str, data: dict):
        if client_id in self.clients:
            await self.clients[client_id].send_json(data)


ws_handler = WsHandler()