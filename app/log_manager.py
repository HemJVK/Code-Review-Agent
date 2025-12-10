import asyncio
from typing import Dict, List
from fastapi import WebSocket

class LogStreamManager:
    """
    Manages active WebSocket connections for streaming execution logs.
    Maps run_id -> List[WebSocket].
    """
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, run_id: str):
        await websocket.accept()
        if run_id not in self.active_connections:
            self.active_connections[run_id] = []
        self.active_connections[run_id].append(websocket)
        # Send a handshake message
        await websocket.send_text(f"[System] Connected to log stream for run: {run_id}")

    def disconnect(self, websocket: WebSocket, run_id: str):
        if run_id in self.active_connections:
            if websocket in self.active_connections[run_id]:
                self.active_connections[run_id].remove(websocket)

    async def broadcast_log(self, run_id: str, message: str):
        """Push a log message to all clients listening to this run_id."""
        if run_id in self.active_connections:
            # Send to all connected sockets for this run
            for connection in self.active_connections[run_id]:
                try:
                    await connection.send_text(message)
                except Exception:
                    # Connection likely dead, ignore for now
                    pass

manager = LogStreamManager()