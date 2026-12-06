from fastapi import FastAPI
from app.models.user import User
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.conversation import Conversation
from app.models.message import Message
from app.api.documents import router as documents_router
from app.api.auth import router as auth_router
from app.api.conversations import router as conversations_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI Knowledge Assistant",
    description="An AI-powered document question-answering system",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(documents_router)
app.include_router(auth_router)
app.include_router(conversations_router)


@app.get("/")
def home():
    return {
        "message": "AI Knowledge Assistant API is running!"
    }