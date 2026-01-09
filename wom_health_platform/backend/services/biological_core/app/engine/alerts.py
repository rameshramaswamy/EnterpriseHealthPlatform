# Rule-based Notification Logic
from datetime import date
from typing import List, Optional
from pydantic import BaseModel
from .cycle import CyclePrediction
from .axioms import AVG_LUTEAL_PHASE

class Alert(BaseModel):
    type: str  # e.g., "info", "warning", "action"
    title: str
    message: str
    priority: int # 1 (High) to 5 (Low)

def generate_daily_alerts(prediction: CyclePrediction, target_date: date) -> List[Alert]:
    """
    Evaluates the prediction against a specific date to generate UI alerts.
    """
    alerts = []
    
    # 1. Period Proximity (PMS Warning)
    days_until_period = (prediction.predicted_next_period - target_date).days
    
    if 0 <= days_until_period <= 3:
        alerts.append(Alert(
            type="info",
            title="Period Coming Soon",
            message=f"Your period is likely to start in {days_until_period} days.",
            priority=1
        ))
    
    # 2. Fertile Window (Conception Logic)
    if prediction.fertile_window_start <= target_date <= prediction.fertile_window_end:
        is_peak = target_date == prediction.ovulation_date
        alerts.append(Alert(
            type="action",
            title="High Fertility",
            message="You are in your fertile window." + (" Peak fertility today." if is_peak else ""),
            priority=2
        ))

    # 3. Luteal Phase Check (Mood Context)
    # If in Luteal phase, explain potential mood dips
    for phase in prediction.phases:
        if phase.phase == "luteal" and phase.start_date <= target_date <= phase.end_date:
            # Only trigger this alert in the second half of Luteal (PMS time)
            days_into_luteal = (target_date - phase.start_date).days
            if days_into_luteal > 7:
                 alerts.append(Alert(
                    type="info",
                    title="Luteal Phase",
                    message="Progesterone is high. You might feel lower energy or mood shifts.",
                    priority=4
                ))
            break

    return sorted(alerts, key=lambda x: x.priority)