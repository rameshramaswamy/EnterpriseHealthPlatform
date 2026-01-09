from hypothesis import given, strategies as st
from datetime import date, timedelta
import pytest
from backend.services.biological_core.app.schemas import CalculationRequest
from backend.services.biological_core.app.engine.cycle import calculate_cycle

# Strategy: Generate random dates between 2000 and 2030
date_strategy = st.dates(min_value=date(2000, 1, 1), max_value=date(2030, 12, 31))

# Strategy: Random realistic cycle lengths
cycle_len_strategy = st.integers(min_value=21, max_value=45)

# Strategy: Random period lengths
period_len_strategy = st.integers(min_value=2, max_value=10)

@given(
    last_period=date_strategy,
    cycle_len=cycle_len_strategy,
    period_len=period_len_strategy
)
def test_engine_stability_fuzzing(last_period, cycle_len, period_len):
    """
    FUZZ TESTING: This runs 100s of times with random valid inputs.
    It ensures the engine NEVER crashes due to date math errors.
    """
    
    # 1. Constraint: Period must be < Cycle (otherwise Validation Error is expected)
    if period_len >= cycle_len:
        # We expect a validation error, so we skip this test case or catch it
        return 

    # 2. Constraint: Last period cannot be in future (relative to execution)
    if last_period > date.today():
        return

    try:
        req = CalculationRequest(
            last_period_start=last_period,
            avg_cycle_length=cycle_len,
            avg_period_length=period_len
        )
        
        result = calculate_cycle(req)
        
        # 3. Invariants (Things that must ALWAYS be true)
        
        # Ovulation is always before Next Period
        assert result.ovulation_date < result.predicted_next_period
        
        # Fertile window is around ovulation
        assert result.fertile_window_start < result.ovulation_date < result.fertile_window_end
        
        # Phases must cover the timeline (simplified check)
        assert len(result.phases) > 0
        
    except ValueError:
        # Pydantic caught a bad input, which is good
        pass
    except Exception as e:
        pytest.fail(f"CRASH with inputs: {last_period}, {cycle_len}, {period_len}. Error: {e}")