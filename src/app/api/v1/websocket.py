import json
from collections import defaultdict

from fastapi import WebSocket, WebSocketDisconnect, APIRouter, HTTPException, Query, Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.app.repositories.messages_repo import MessageRepository
from src.app.services.message_service import MessageService
from src.app.pydantic_schemas.message_model import MessageCreate, MessageRead
from src.app.pydantic_schemas.websocket_models import WsEvent, NewMessageEvent
from src.database.session import get_db
from pydantic import BaseModel
from uuid import UUID
import asyncio

ws = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.conversation_connections = defaultdict(set)
        self.socket_subscriptions = defaultdict(set)
        self.user_connections = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()

        async with self._lock:
            if user_id not in self.user_connections:
                self.user_connections[user_id] = set()
            self.user_connections[user_id].add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.user_connections = {
            uid: {ws for ws in sockets if ws != websocket}
            for uid, sockets in self.user_connections.items()
        }

        self.socket_subscriptions.pop(websocket, None)

    def subscribe(self, websocket: WebSocket, conversation_id: str):
        self.conversation_connections[conversation_id].add(websocket)
        self.socket_subscriptions[websocket].add(conversation_id)

    async def broadcast_to_user(self, user_id: str, event: BaseModel):
        payload = event.model_dump(mode='json')
        for ws in list(self.user_connections.get(user_id, [])):
            try:
                await ws.send_json(payload)
            except RuntimeError:
                # соединение закрыто, удаляем из списка
                self.user_connections[user_id].discard(ws)

    async def broadcast_to_conversation(
        self,
        conversation_id: str,
        event: BaseModel
    ):
        payload = event.model_dump(mode="json")
        print(event.data)

        for ws in self.conversation_connections.get(conversation_id, []):
            await ws.send_json(payload)

manager = ConnectionManager()


@ws.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket,
                             user_id: UUID = Query(...),
                             session: AsyncSession = Depends(get_db)):
    await manager.connect(websocket, str(user_id))
    service = MessageService(MessageRepository(session))

    try:
        while True:
            data = await websocket.receive_json()

            event = data["event"]
            if event == "subscribe":
                manager.subscribe(
                    websocket,
                    data["conversation_id"]
                )

            elif event == "new_message":
                dto = MessageCreate.model_validate(data["data"])

                message = await service.create_message(dto)
                await manager.broadcast_to_conversation(
                    str(message.conversation_id),
                    NewMessageEvent(data=message)
                )
                await session.commit()

    except WebSocketDisconnect:
        manager.disconnect(websocket)