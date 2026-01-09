import uuid
from sqlalchemy import Column, String, Float, DateTime, Text, Index
from sqlalchemy.sql import func
from backend.lib.shared_core.db import Base

class SymptomLog(Base):
    __tablename__ = "symptom_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False, index=True)
    
    # Time-Series Dimension
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    
    # Data Payload
    category = Column(String, nullable=False) # e.g., "temperature", "flow", "mood", "symptom"
    key = Column(String, nullable=False)      # e.g., "bbt_celsius", "level", "anxiety", "headache"
    value = Column(String, nullable=False)    # e.g., "36.6", "heavy", "high", "present"
    
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Composite Index for frequent queries: "Give me User X's logs for last month"
    __table_args__ = (
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
    )