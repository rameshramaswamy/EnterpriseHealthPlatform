from pydantic import BaseModel, Field, field_validator
from typing import List, Dict
from enum import Enum
import math

class CycleState(str, Enum):
    MENSTRUAL = "MENSTRUAL"
    FOLLICULAR = "FOLLICULAR"
    OVULATION = "OVULATION"
    LUTEAL = "LUTEAL"

class DailyReading(BaseModel):
    day_index: int = Field(..., ge=0, le=365)
    bbt: float = Field(..., ge=35.0, le=42.0, description="Celsius Temp")
    hrv: float = Field(..., ge=10.0, le=200.0, description="HRV in ms")

    @field_validator('bbt', 'hrv')
    def check_nan(cls, v):
        if math.isnan(v) or math.isinf(v):
            raise ValueError("Input cannot be NaN or Inf")
        return v

class InferenceRequest(BaseModel):
    user_id: str
    cycle_id: str
    # Limit list size to prevent Memory DOS attacks
    readings: List[DailyReading] = Field(..., min_length=2, max_length=100) 


class InferenceResponse(BaseModel):
    current_state: CycleState
    confidence: float
    state_probabilities: Dict[str, float]
    model_version: str