from fastapi import FastAPI, Query
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import torch, pandas as pd, numpy as np
from pathlib import Path
from src.models.lstm import LSTMForecaster
from src.integrations.carbon import get_carbon_intensity
from src.integrations.grid import get_grid_mix
from src.integrations.workload import get_cloud_load_signal

app = FastAPI(title="Green Cloud Forecasting API")

REQUESTS = Counter('gc_requests_total', 'Total requests')
LAT_HIST = Histogram('gc_latency_seconds', 'Latency histogram')

REGISTRY_DIR = Path('models/lstm_baseline')

def load_model():
    ckpt = torch.load(REGISTRY_DIR/'model.pt', map_location='cpu')
    model = LSTMForecaster(in_dim=len(ckpt['features']), out_horizon=ckpt['horizon'])
    model.load_state_dict(ckpt['state_dict'])
    model.eval()
    return model, ckpt

MODEL, CKPT = None, None

@app.on_event("startup")
def _startup():
    global MODEL, CKPT
    MODEL, CKPT = load_model()

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/healthz")
def health():
    return {"ok": True}

@app.get("/predict")
def predict(horizon: int = Query(24, ge=1, le=168)):
    REQUESTS.inc()
    import time; start=time.time()
    # Build a simple last-window feature vector from recent mocks
    feats = {k: [] for k in CKPT['features']}
    # Synthetic snapshot: use mocks to fill a single-step window replicated
    grid = get_grid_mix(); carbon = get_carbon_intensity(); load = get_cloud_load_signal()
    base = {
        'solar': grid['solar'], 'wind': grid['wind'], 'renewable_share': grid['renewable_share'],
        'cloud_load': load, 'carbon_intensity': carbon
    }
    # Fill required lag/roll features as constant snapshot for demo
    for k in list(feats.keys()):
        key = k.split('_lag')[0].split('_roll')[0]
        feats[k] = base.get(key, 0.0)

    x = np.array([[list(feats.values())]*48], dtype='float32')  # (1, window, features)
    with torch.no_grad():
        y = MODEL(torch.tensor(x)).numpy().flatten()[:horizon].tolist()

    latency = time.time()-start; LAT_HIST.observe(latency)
    return {"horizon": horizon, "prediction": y, "carbon_intensity_now": carbon, "renewable_share_now": grid['renewable_share']}
