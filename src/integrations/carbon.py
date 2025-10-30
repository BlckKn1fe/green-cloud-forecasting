import os, time, random

def get_carbon_intensity(region: str='US-WEST') -> float:
    """Return gCO2/kWh. Mock in MODE=mock."""
    if os.environ.get('MODE','mock') == 'mock':
        base = 300.0 if 'WEST' in region else 400.0
        return max(80.0, base + random.uniform(-50, 50))
    # Real impl would call an API (ElectricityMaps, WattTime, etc.)
    raise NotImplementedError('Provide credentials & API code.')
