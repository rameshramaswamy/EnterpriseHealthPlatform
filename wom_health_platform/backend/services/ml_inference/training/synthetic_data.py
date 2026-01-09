import numpy as np
import pandas as pd
from typing import List, Tuple

# Constants
TEMP_BASE = 36.4  # Celsius (Follicular)
TEMP_SHIFT = 0.4  # Celsius Increase (Luteal)
HRV_BASE = 60.0   # ms
HRV_DROP = 5.0    # ms (Luteal stress)

def generate_cycle(
    cycle_id: int, 
    length: int = 28, 
    noise_level: float = 0.1
) -> pd.DataFrame:
    """
    Generates one cycle of biological signals (Temperature, HRV) 
    labeled with the ground-truth state.
    """
    
    # Define ideal phase lengths for a standard 28-day cycle
    # Scale these roughly if length != 28
    m_len = 5   # Menstrual
    f_len = 9   # Follicular
    o_len = 1   # Ovulation
    l_len = length - (m_len + f_len + o_len) # Luteal (Remaining)
    
    # 0=Menstrual, 1=Follicular, 2=Ovulation, 3=Luteal
    states = ([0]*m_len) + ([1]*f_len) + ([2]*o_len) + ([3]*l_len)
    
    # Generate Signals
    temps = []
    hrvs = []
    
    for state in states:
        # Menstrual/Follicular: Low Temp, High HRV
        if state in [0, 1]:
            t = np.random.normal(TEMP_BASE, noise_level)
            h = np.random.normal(HRV_BASE, 5.0)
            
        # Ovulation: Dip in Temp (sometimes), variable HRV
        elif state == 2:
            t = np.random.normal(TEMP_BASE - 0.1, noise_level)
            h = np.random.normal(HRV_BASE, 5.0)
            
        # Luteal: High Temp (Progesterone), Lower HRV
        elif state == 3:
            t = np.random.normal(TEMP_BASE + TEMP_SHIFT, noise_level)
            h = np.random.normal(HRV_BASE - HRV_DROP, 5.0)
            
        temps.append(t)
        hrvs.append(h)
        
    return pd.DataFrame({
        "cycle_id": cycle_id,
        "day_index": range(len(states)),
        "bbt": temps,
        "hrv": hrvs,
        "state": states
    })

def generate_dataset(num_cycles: int = 100) -> pd.DataFrame:
    cycles = []
    for i in range(num_cycles):
        # Vary cycle length to make model robust (26 to 32 days)
        length = np.random.randint(26, 33)
        df = generate_cycle(i, length=length)
        cycles.append(df)
    return pd.concat(cycles, ignore_index=True)