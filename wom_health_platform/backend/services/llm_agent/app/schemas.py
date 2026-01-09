
from typing import Optional, List
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    user_id: str
    message: str  

class UIWidget(BaseModel):
    widget_type: str = Field(..., description="e.g., 'calendar', 'video', 'symptom_log'")
    data: dict = Field(..., description="Data needed to render the widget")

class AgentResponse(BaseModel):
    """
    The LLM must adhere to this structure.
    """
    chat_text: str
    suggested_actions: List[UIWidget] = Field(default_factory=list)