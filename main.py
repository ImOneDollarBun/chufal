from src.app.api.v1.websocket import ws
from src.app.api.v1.messages import messages_router
from src.app.api.v1.users import users_router
from src.app.api.v1.conversations import conversation_router
from src.app.api.v1.search import search_router
from src.app.api.v1.auth import auth_router


from fastapi import FastAPI, Request
import uvicorn
import asyncio

app = FastAPI()

# @app.post("/conversations/create")
# async def test(conversation: Request):
#     print(await conversation.body())

app.include_router(ws)
app.include_router(messages_router)
app.include_router(users_router)
app.include_router(conversation_router)
app.include_router(search_router)
app.include_router(auth_router)

if __name__ == "__main__":
    uvicorn.run(app, host="192.168.0.8", port=8000)