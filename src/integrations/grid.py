import os, random

def get_grid_mix(region: str='US-WEST') -> dict:
    """Return renewable share estimates. Mock in MODE=mock."""
    if os.environ.get('MODE','mock') == 'mock':
        solar = max(0.0, min(0.7, random.random()*0.6))
        wind = max(0.0, min(0.7, random.random()*0.5))
        return {'solar': solar, 'wind': wind, 'renewable_share': min(1.0, solar+wind)}
    raise NotImplementedError()
