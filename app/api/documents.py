
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
    Form,
    Query
)
from sqlalchemy.orm import Session

from pypdf import PdfReader

from app.models.document import Document
from app.models.conversation import Conversation
from app.models.user import User
from app.services.document_processor import process_document
from app.services.search_service import search_similar_chunks
from app.services.rag_service import answer_question
from app.core.database import get_db
from app.utils.dependencies import get_current_user
from app.schemas.search import SearchRequest, AskRequest


router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024

UPLOAD_DIR.mkdir(exist_ok=True)


def get_owned_conversation(
    conversation_id: int,
    user_id: int,
    db: Session
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return conversation


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    conversation_id: int = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_conversation(
        conversation_id,
        current_user.id,
        db
    )

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit"
        )

    try:
        reader = PdfReader(file.file)

        if not reader.pages:
            raise HTTPException(
                status_code=422,
                detail="PDF contains no pages"
            )

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=422,
            detail="Invalid or corrupted PDF file"
        )
    finally:
        file.file.seek(0)

    unique_filename = f"{uuid.uuid4()}.pdf"
    file_path = UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    new_document = Document(
        filename=file.filename,
        stored_filename=unique_filename,
        owner_id=current_user.id,
        conversation_id=conversation_id
    )

    try:
        db.add(new_document)
        db.commit()
        db.refresh(new_document)

        total_chunks = process_document(
            file_path=file_path,
            document_id=new_document.id,
            db=db
        )

    except ValueError as e:
        db.rollback()

        if new_document.id is not None:
            db.query(Document).filter(
                Document.id == new_document.id
            ).delete(synchronize_session=False)
            db.commit()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=422,
            detail=str(e)
        )

    except Exception:
        db.rollback()

        if new_document.id is not None:
            db.query(Document).filter(
                Document.id == new_document.id
            ).delete(synchronize_session=False)
            db.commit()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        )

    return {
        "message": "PDF uploaded and processed successfully",
        "document_id": new_document.id,
        "original_filename": new_document.filename,
        "saved_filename": new_document.stored_filename,
        "uploaded_by": current_user.username,
        "owner_id": new_document.owner_id,
        "conversation_id": new_document.conversation_id,
        "chunks_created": total_chunks
    }


@router.get("/")
def list_documents(
    conversation_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_conversation(
        conversation_id,
        current_user.id,
        db
    )

    documents = (
        db.query(Document)
        .filter(
            Document.owner_id == current_user.id,
            Document.conversation_id == conversation_id
        )
        .order_by(Document.created_at.desc())
        .all()
    )

    return {
        "user": current_user.username,
        "conversation_id": conversation_id,
        "documents": [
            {
                "document_id": document.id,
                "filename": document.filename,
                "uploaded_at": document.created_at
            }
            for document in documents
        ]
    }


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.owner_id == current_user.id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = (
        UPLOAD_DIR / document.stored_filename
        if document.stored_filename
        else None
    )

    db.delete(document)
    db.commit()

    if file_path and file_path.exists():
        file_path.unlink()

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }


@router.post("/search")
def search_documents(
    request: SearchRequest,
    conversation_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_conversation(
        conversation_id,
        current_user.id,
        db
    )

    results = search_similar_chunks(
        query=request.query,
        user_id=current_user.id,
        conversation_id=conversation_id,
        db=db,
        limit=request.limit
    )

    return {
        "query": request.query,
        "results_count": len(results),
        "results": results
    }


@router.post("/ask")
def ask_question(
    request: AskRequest,
    conversation_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_owned_conversation(
        conversation_id,
        current_user.id,
        db
    )

    result = answer_question(
        query=request.query,
        user_id=current_user.id,
        conversation_id=conversation_id,
        db=db
    )

    return result
