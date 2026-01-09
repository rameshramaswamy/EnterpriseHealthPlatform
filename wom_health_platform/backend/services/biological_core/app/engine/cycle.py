from datetime import timedelta, date
from typing import List
from .axioms import AVG_LUTEAL_PHASE 

from backend.services.biological_core.app.engine.axioms import (
    MIN_HEALTHY_CYCLE, 
    MAX_HEALTHY_CYCLE
)

from backend.services.biological_core.app.schemas import (
    CalculationRequest, 
    CyclePrediction, 
    PhaseWindow, 
    PhaseName, 
    PredictionConfidence
)
from backend.services.biological_core.app.engine.axioms import (
    AVG_LUTEAL_PHASE,
    SPERM_SURVIVAL_DAYS,
    IRREGULARITY_THRESHOLD_SD
)


def _detect_anomalies(request: CalculationRequest) -> List[str]:
    flags = []
    
    # 1. Polymenorrhea (Frequent periods)
    if request.avg_cycle_length < MIN_HEALTHY_CYCLE:
        flags.append("CLINICAL_SHORT_CYCLE")
        
    # 2. Oligomenorrhea (Infrequent periods)
    if request.avg_cycle_length > MAX_HEALTHY_CYCLE:
        flags.append("CLINICAL_LONG_CYCLE")
        
    # 3. Irregularity (High Variance)
    if request.cycle_variability > 5.0: # 5 days standard deviation is high
        flags.append("HIGH_IRREGULARITY")
        
    # 4. Menorrhagia Risk (Long bleeding)
    if request.avg_period_length > 8:
        flags.append("LONG_BLEEDING_WINDOW")
        
    return flags

@lru_cache(maxsize=1024)
def calculate_cycle(request: CalculationRequest) -> CyclePrediction:
    """
    Pure deterministic calculation of the menstrual cycle based on the 
    Standard Rhythm Method and Luteal Phase constants.
    
    Logic:
    1. Projects next period based on average cycle length.
    2. Back-calculates Ovulation (Next Period - 14 days).
    3. Derives phases based on these anchors.
    """
    
    # --- 1. Basic Timeline Math ---
    start_date = request.last_period_start
    
    # Forecast Next Period (Anchor A)
    predicted_next_period = start_date + timedelta(days=request.avg_cycle_length)
    
    # Back-calculate Ovulation (Anchor B)
    # Axiom: Luteal phase is consistent (approx 14 days)
    ovulation_date = predicted_next_period - timedelta(days=AVG_LUTEAL_PHASE)
    
    # Calculate Fertile Window
    # Axiom: Sperm lives ~5 days, Egg lives ~24h (1 day)
    fertile_window_start = ovulation_date - timedelta(days=SPERM_SURVIVAL_DAYS)
    fertile_window_end = ovulation_date + timedelta(days=1) 

    # --- 2. Determine Confidence ---
    # High variability (Standard Deviation) reduces confidence in the prediction
    confidence = PredictionConfidence.HIGH
    if request.cycle_variability > IRREGULARITY_THRESHOLD_SD:
        confidence = PredictionConfidence.LOW
    elif request.cycle_variability > 1.5:
        confidence = PredictionConfidence.MEDIUM

    # --- 3. Construct Phases ---
    phases = _construct_phases(
        start_date=start_date,
        period_length=request.avg_period_length,
        ovulation_date=ovulation_date,
        next_period_date=predicted_next_period
    )

    flags = _detect_anomalies(request)

    return CyclePrediction(
        last_period_start=start_date,
        predicted_next_period=predicted_next_period,
        ovulation_date=ovulation_date,
        fertile_window_start=fertile_window_start,
        fertile_window_end=fertile_window_end,
        phases=phases,
        medical_flags=flags,
        confidence=confidence
    )

def _construct_phases(
    start_date: date, 
    period_length: int, 
    ovulation_date: date, 
    next_period_date: date
) -> List[PhaseWindow]:
    """
    Splits the timeline into distinct physiological phases.
    Handles edge cases like short cycles where phases might overlap.
    """
    phases = []

    # --- Phase 1: Menstrual ---
    # From Day 1 to Day X (Bleeding)
    menstrual_end = start_date + timedelta(days=period_length - 1)
    
    # Sanity Check: If period is longer than the time to ovulation (unlikely but possible in disorders), clamp it.
    if menstrual_end >= ovulation_date:
        menstrual_end = ovulation_date - timedelta(days=1)

    phases.append(PhaseWindow(
        phase=PhaseName.MENSTRUAL,
        start_date=start_date,
        end_date=menstrual_end,
        description="Shedding of the uterine lining."
    ))

    # --- Phase 2: Follicular ---
    # From end of period until the day before Ovulation
    follicular_start = menstrual_end + timedelta(days=1)
    follicular_end = ovulation_date - timedelta(days=1)
    
    # Only add if there is a gap between period and ovulation
    if follicular_start <= follicular_end:
        phases.append(PhaseWindow(
            phase=PhaseName.FOLLICULAR,
            start_date=follicular_start,
            end_date=follicular_end,
            description="Rising estrogen, follicle maturation."
        ))

    # --- Phase 3: Ovulation ---
    # The release event (treated as a specific day)
    phases.append(PhaseWindow(
        phase=PhaseName.OVULATION,
        start_date=ovulation_date,
        end_date=ovulation_date,
        description="Release of the egg. Peak fertility."
    ))

    # --- Phase 4: Luteal ---
    # From Ovulation + 1 until the day before next period
    luteal_start = ovulation_date + timedelta(days=1)
    luteal_end = next_period_date - timedelta(days=1)
    
    if luteal_start <= luteal_end:
        phases.append(PhaseWindow(
            phase=PhaseName.LUTEAL,
            start_date=luteal_start,
            end_date=luteal_end,
            description="Progesterone dominance. Premenstrual symptoms may occur."
        ))

    return phases