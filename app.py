import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List

app = FastAPI()

# Frontend se connect karne ke liye CORS permission
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # GitHub Pages ya local file se connect karne ke liye
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Saare live users ki list track karne ke liye manager
class ChatManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        # Ek bande ka message baaki sabhi logon ko bhej do
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                pass

manager = ChatManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # User se message receive karo
            data = await websocket.receive_text()
            # Sabko live bhej do
            await manager.broadcast(data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
