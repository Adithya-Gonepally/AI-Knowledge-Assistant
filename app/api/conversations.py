from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.conversation import MessageCreate
from app.models.message import Message
from app.schemas.conversation import MessageResponse
from app.core.database import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse
)
from app.schemas.conversation import ConversationUpdate
from app.utils.dependencies import get_current_user
from app.services.rag_service import answer_question
from app.schemas.conversation import ConversationAskRequest

router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)

@router.get("/test")
def test_conversations():
    return {
        "message": "Conversations router is working!"
    }


@router.post("/", response_model=ConversationResponse)
def create_conversation(
    request: ConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = Conversation(
        title=request.title,
        user_id=current_user.id
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation

@router.get("/", response_model=list[ConversationResponse])
def get_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversations = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.created_at.desc())
        .all()
    )

    return conversations


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    return messages


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
def create_message(
    conversation_id: int,
    request: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    message = Message(
        conversation_id=conversation_id,
        role=request.role,
        content=request.content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


@router.post("/{conversation_id}/ask")
def ask_in_conversation(
    conversation_id: int,
    request: ConversationAskRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    previous_messages = (
    db.query(Message)
    .filter(Message.conversation_id == conversation_id)
    .order_by(Message.created_at.desc())
    .limit(10)
    .all()
)

    previous_messages.reverse() 

    chat_history = "\n".join(
    [
        f"{message.role.capitalize()}: {message.content}"
        for message in previous_messages
    ]
)

    user_message = Message(
        conversation_id=conversation_id,
        role="user",
        content=request.content
    )

    db.add(user_message)
    db.commit()

    result = answer_question(
    query=request.content,
    user_id=current_user.id,
    conversation_id=conversation_id,
    db=db,
    chat_history=chat_history
)

    assistant_message = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=result["answer"]
    )

    db.add(assistant_message)
    db.commit()
    db.refresh(assistant_message)

    return {
        "conversation_id": conversation_id,
        "answer": result["answer"],
        "sources": result["sources"]
    }


@router.patch("/{conversation_id}")
def rename_conversation(
    conversation_id: int,
    request: ConversationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    conversation.title = request.title.strip()
    db.commit()
    db.refresh(conversation)

    return {
        "message": "Conversation renamed successfully",
        "conversation": conversation
    }



from pathlib import Path

UPLOAD_DIR = Path("uploads")


@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    # Collect associated PDF paths before deleting the records.
    file_paths = [
        UPLOAD_DIR / document.stored_filename
        for document in conversation.documents
        if document.stored_filename
    ]

    db.delete(conversation)
    db.commit()

    # Remove physical files after the database transaction succeeds.
    for file_path in file_paths:
        try:
            if file_path.exists():
                file_path.unlink()
        except OSError:
            # Database deletion has succeeded; a leftover file
            # can be cleaned up separately.
            pass

    return {
        "message": "Conversation deleted successfully",
        "conversation_id": conversation_id
    }
