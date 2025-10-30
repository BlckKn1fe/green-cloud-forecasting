import os, random
from datetime import datetime

def get_cloud_load_signal() -> float:
    """Return normalized load [0,1] from monitoring. Mock for local."""
    if os.environ.get('MODE','mock') == 'mock':
        # simple diurnal curve
        h = datetime.utcnow().hour
        return max(0.0, min(1.0, (abs(h-12)/12)*0.7 + random.random()*0.3))
    raise NotImplementedError()
