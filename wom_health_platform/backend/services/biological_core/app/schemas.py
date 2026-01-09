from pydantic import BaseModel, Field, model_validator
from datetime import date
from enum import Enum
from typing import Dict, List, Optional

class PhaseName(str, Enum):
    MENSTRUAL = "menstrual"
    FOLLICULAR = "follicular"
    OVULATION = "ovulation"
    LUTEAL = "luteal"

class PredictionConfidence(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class PhaseWindow(BaseModel):
    phase: PhaseName
    start_date: date
    end_date: date
    description: str

class CalculationRequest(BaseModel):
    last_period_start: date
    avg_cycle_length: int = Field(..., ge=21, le=90, description="Cycles <21 or >90 are treated as outliers")
    avg_period_length: int = Field(default=5, ge=2, le=14)
    cycle_variability: float = Field(default=0.0, ge=0.0)

    known_luteal_phase: Optional[int] = Field(default=None, ge=10, le=16) 
    cycle_variability: float = Field(default=0.0, ge=0.0)
    
    # 1. Enable Hashing for Caching
    model_config = {"frozen": True}

    # 2. Defensive Validation
    @model_validator(mode='after')
    def check_biological_logic(self):
        # Axiom: Period cannot be longer than the cycle itself
        if self.avg_period_length >= self.avg_cycle_length:
            raise ValueError("Period length cannot exceed cycle length")
        
        # Axiom: Future dates for 'last period' are impossible for history-based prediction
        if self.last_period_start > date.today():
             raise ValueError("Last period start cannot be in the future")
             
        return self

class CyclePrediction(BaseModel):
    last_period_start: date
    predicted_next_period: date
    ovulation_date: date
    fertile_window_start: date
    fertile_window_end: date
    phases: List[PhaseWindow]
    confidence: PredictionConfidence
    medical_flags: List[str] = [] # e.g., ["SHORT_CYCLE", "HIGH_VARIABILITY"]

class BatchCalculationRequest(BaseModel):
    # Key: User ID or Correlation ID, Value: The request inputs
    requests: Dict[str, CalculationRequest]

class BatchCalculationResponse(BaseModel):
    # Key: User ID, Value: The prediction result
    results: Dict[str, CyclePrediction]
    failed_ids: Dict[str, str] # ID -> Error Message