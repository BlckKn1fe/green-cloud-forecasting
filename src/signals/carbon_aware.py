from __future__ import annotations
import numpy as np

def carbon_aware_score(pred_load: list[float], carbon_now: float, renewable_share_now: float) -> float:
    """Simple score in [0,1]; higher means better time to run jobs.
    Factors: lower load, lower carbon, higher renewables -> higher score."""
    load_term = 1 - min(1.0, np.mean(pred_load))
    carbon_term = max(0.0, min(1.0, 1 - carbon_now/600.0))
    ren_term = max(0.0, min(1.0, renewable_share_now))
    return float(0.4*load_term + 0.4*carbon_term + 0.2*ren_term)
