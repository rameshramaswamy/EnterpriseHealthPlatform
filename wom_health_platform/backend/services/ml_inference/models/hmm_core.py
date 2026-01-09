import numpy as np
import joblib
from hmmlearn import hmm
from typing import Optional
from numba import jit
import numpy as np

# OPTIMIZATION: JIT Compile the data transformation
@jit(nopython=True)
def fast_prep_data(bbt_array, hrv_array):
    """
    Optimized NumPy array creation. 
    Useful if handling batch sizes of 10k+ rows.
    """
    n = len(bbt_array)
    X = np.empty((n, 2), dtype=np.float64)
    for i in range(n):
        X[i, 0] = bbt_array[i]
        X[i, 1] = hrv_array[i]
    return X


class CycleHMM:
    def __init__(self, n_components: int = 4):
        """
        States: 0=Menstrual, 1=Follicular, 2=Ovulation, 3=Luteal
        """
        self.n_components = n_components
        self.model = hmm.GaussianHMM(
            n_components=n_components, 
            covariance_type="diag", 
            n_iter=100,
            random_state=42
        )
        
    def _init_priors(self):
        """
        Enforce biological logic so the unsupervised model doesn't learn nonsense.
        """
        # 1. Start Probability: Always start at State 0 (Menstrual)
        self.model.startprob_ = np.array([1.0, 0.0, 0.0, 0.0])
        
        # 2. Transition Matrix (Left-to-Right logic)
        # You stay in state i, or move to i+1. You rarely skip or go back.
        # Rows sum to 1.0
        self.model.transmat_ = np.array([
            [0.8, 0.2, 0.0, 0.0], # From Menstrual
            [0.0, 0.9, 0.1, 0.0], # From Follicular
            [0.0, 0.0, 0.5, 0.5], # From Ovulation (Short phase)
            [0.1, 0.0, 0.0, 0.9], # From Luteal (Loops back to Menstrual)
        ])
        
        # 3. Means (Approximate priors for Temperature, HRV)
        # [Temp, HRV]
        self.model.means_ = np.array([
            [36.4, 60.0], # Menstrual
            [36.4, 60.0], # Follicular
            [36.3, 60.0], # Ovulation
            [36.8, 55.0], # Luteal
        ])
        
        # 4. Covars (Variance)
        self.model.covars_ = np.tile([0.1, 5.0], (4, 1))

    def train(self, X: np.ndarray, lengths: Optional[list] = None):
        # We assume X is [n_samples, n_features]
        # We force init parameters to guide the learning
        self._init_priors()
        self.model.fit(X, lengths)
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)
        
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(X)
        
    def save(self, path: str):
        joblib.dump(self.model, path)
        
    def load(self, path: str):
        self.model = joblib.load(path)