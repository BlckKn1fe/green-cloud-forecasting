import argparse, pandas as pd, numpy as np, torch
from pathlib import Path
from torch.utils.data import DataLoader, TensorDataset
from tqdm import tqdm
from src.utils.config import load_yaml, set_seed
from src.utils.io import ensure_dir, save_json
from .lstm import LSTMForecaster

TARGET = 'cloud_load'

def make_dataset(df, horizon=24, window=48):
    features = [c for c in df.columns if c not in ['timestamp', TARGET]]
    X, Y = [], []
    vals = df[features].values.astype('float32')
    tgt = df[TARGET].values.astype('float32')
    for i in range(window, len(df)-horizon):
        X.append(vals[i-window:i, :])
        Y.append(tgt[i:i+horizon])
    X = np.stack(X); Y = np.stack(Y)
    return features, X, Y

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', required=True)
    args = ap.parse_args()
    cfg = load_yaml(args.config)
    set_seed(cfg['seed'])
    features_path = Path(cfg['data']['processed_dir'])/'features.parquet'
    df = pd.read_parquet(features_path)
    features, X, Y = make_dataset(df, horizon=cfg['data']['horizon'], window=48)
    n = int(0.8*len(X))
    Xtr, Xte = X[:n], X[n:]
    Ytr, Yte = Y[:n], Y[n:]
    tr = DataLoader(TensorDataset(torch.tensor(Xtr), torch.tensor(Ytr)), batch_size=cfg['train']['batch_size'], shuffle=True)
    te = DataLoader(TensorDataset(torch.tensor(Xte), torch.tensor(Yte)), batch_size=cfg['train']['batch_size'], shuffle=False)

    model = LSTMForecaster(in_dim=X.shape[-1], hidden=cfg['model']['hidden'], layers=cfg['model']['layers'],
                           dropout=cfg['model']['dropout'], out_horizon=cfg['data']['horizon'])
    opt = torch.optim.Adam(model.parameters(), lr=cfg['train']['lr'])
    loss_fn = torch.nn.MSELoss()

    for ep in range(cfg['train']['epochs']):
        model.train()
        for xb, yb in tqdm(tr, desc=f'epoch {ep+1}'):
            opt.zero_grad()
            pred = model(xb)
            loss = loss_fn(pred, yb)
            loss.backward(); opt.step()

    # Eval
    model.eval()
    with torch.no_grad():
        preds = []
        for xb, _ in te:
            preds.append(model(xb).numpy())
        import numpy as np
        preds = np.concatenate(preds, axis=0)
        ytrue = Yte
        mse = float(((preds - ytrue)**2).mean())
        mae = float(np.abs(preds - ytrue).mean())

    # Save model & metadata
    reg = Path(cfg['registry']['dir']); ensure_dir(reg)
    torch.save({'state_dict': model.state_dict(), 'features': features, 'horizon': cfg['data']['horizon']}, reg/'model.pt')
    save_json(reg/'metrics.json', {'mse': mse, 'mae': mae, 'features': features})
    print(f"Saved model to {reg}, MSE={mse:.4f}, MAE={mae:.4f}")

if __name__ == '__main__':
    main()
