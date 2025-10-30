import argparse, pandas as pd, numpy as np
from pathlib import Path
from src.utils.io import ensure_dir

def add_time_features(df):
    df['hour'] = df['timestamp'].dt.hour
    df['dow'] = df['timestamp'].dt.dayofweek
    df['month'] = df['timestamp'].dt.month
    for col in ['solar','wind','renewable_share','cloud_load','carbon_intensity']:
        for l in [1,2,3,6,12,24]:
            df[f'{col}_lag{l}'] = df[col].shift(l)
        df[f'{col}_roll24'] = df[col].rolling(24).mean()
    return df

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--inp', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    raw = Path(args.inp)/'synthetic.csv'
    out = Path(args.out); ensure_dir(out)
    df = pd.read_csv(raw, parse_dates=['timestamp'])
    df = add_time_features(df).dropna()
    df.to_parquet(out/'features.parquet')
    print(f'Wrote {out}/features.parquet')

if __name__ == '__main__':
    main()
