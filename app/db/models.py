"""
Database models
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime
from .database import Base


class Face(Base):
    """
    Face model for storing face embeddings
    
    Table: faces
    -------------------------
    id          TEXT (UUID)
    name        TEXT
    embedding   TEXT (JSON of float list length 512)
    image_path  TEXT
    created_at  TIMESTAMP
    """
    __tablename__ = "faces"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False, index=True)
    embedding = Column(Text, nullable=False)  # JSON string of embedding list
    image_path = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Face(id={self.id}, name={self.name})>"
