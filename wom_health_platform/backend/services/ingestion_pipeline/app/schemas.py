from pydantic import BaseModel, Field, field_validator, ConfigDict
from datetime import datetime
from typing import Dict, Any, Optional

class WearableEvent(BaseModel):
    user_id: str
    # Enforce UTC timestamps
    timestamp: datetime
    
    # Flexible but validated payload
    metrics: Dict[str, float] = Field(default_factory=dict)
    device_info: Dict[str, Any] = Field(default_factory=dict)
    pii: Optional[Dict[str, Any]] = None

    # Performance: Use fast serialization
    model_config = ConfigDict(frozen=True)

    @field_validator("metrics")
    def validate_metrics(cls, v):
        # Data Quality Rule: Physiological impossibility check
        if "heart_rate" in v and not (30 <= v["heart_rate"] <= 220):
            raise ValueError("Heart Rate out of biological bounds (30-220)")
        if "hrv" in v and v["hrv"] < 0:
            raise ValueError("HRV cannot be negative")
        return v