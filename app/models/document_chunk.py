from sqlalchemy import Column, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, Integer, Text, ForeignKey

from app.core.database import Base


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)

    document_id = Column(
        Integer,
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False
    )
    page_number = Column(Integer, nullable=True)
    content = Column(Text, nullable=False)

    embedding = Column(Vector(768), nullable=False)

    document = relationship("Document", back_populates="chunks")