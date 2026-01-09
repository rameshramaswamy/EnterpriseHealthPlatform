from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
import html

class LogCreate(BaseModel):
    timestamp: datetime
    category: str = Field(..., description="Category: temperature, flow, mood")
    key: str = Field(..., description="Specific metric name")
    value: str = Field(..., description="Recorded value")
    notes: Optional[str] = None
    
    @field_validator('notes')
    def sanitize_notes(cls, v):
        if v:
            # Escape HTML characters to prevent Stored XSS
            return html.escape(v)
        return v

class LogResponse(LogCreate):
    id: str
    user_id: str
    created_at: datetime

    class Config:
        from_attributes = True