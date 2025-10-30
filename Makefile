.PHONY: setup train serve test docker

setup:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

train:
	python -m src.models.train --config configs/train_lstm.yaml

serve:
	uvicorn src.service.api:app --port 8000 --host 0.0.0.0

test:
	pytest -q

docker:
	docker build -t green-cloud-forecasting:latest .
