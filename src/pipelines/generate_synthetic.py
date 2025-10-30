import argparse, numpy as np, pandas as pd
from pathlib import Path
from src.utils.io import ensure_dir

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    out = Path(args.out); ensure_dir(out)
    # 60 days hourly
    idx = pd.date_range('2025-01-01', periods=24*60, freq='H')
    rng = np.random.default_rng(42)
    solar = (np.sin((idx.hour/24)*2*np.pi - np.pi/2).clip(0)*rng.uniform(0.4,0.8,len(idx)))
    wind = rng.uniform(0.2,0.6,len(idx))*np.sin((idx.hour/24)*2*np.pi+1.0)+0.3
    renewable_share = np.clip(solar+wind, 0, 1)
    base_load = 0.5 + 0.2*np.sin((idx.hour/24)*2*np.pi) + 0.1*rng.normal(size=len(idx))
    carbon = 450 - 250*renewable_share + 20*rng.normal(size=len(idx))
    df = pd.DataFrame({
        'timestamp': idx,
        'solar': solar,
        'wind': wind,
        'renewable_share': renewable_share,
        'cloud_load': base_load.clip(0,1),
        'carbon_intensity': carbon.clip(50,600)
    })
    df.to_csv(out/'synthetic.csv', index=False)
    print(f'Wrote {out}/synthetic.csv')

if __name__ == '__main__':
    main()
