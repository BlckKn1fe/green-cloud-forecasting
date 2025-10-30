# System Overview

- **Data ingestion** from grid/carbon/workload endpoints (with mocks for local dev)
- **Feature engineering** including lag features, rolling stats, calendar encodings
- **Models**: LSTM (PyTorch) + sklearn baselines (Naive, Linear)
- **API**: FastAPI with `/predict?horizon=24` returning JSON + Prometheus metrics at `/metrics`
- **Deployment**: Dockerfile and K8s manifests
- **Carbon-aware signal** combining forecasted renewable share and carbon intensity
