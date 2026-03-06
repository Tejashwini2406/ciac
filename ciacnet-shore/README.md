# CIAC-Net Shore — Comprehensive README

**CIAC-Net Shore** is a production-ready, modular Python service for the **CIAC-Net (Mumbai Port)** hazard detection system. It ingests weather/ocean data from multiple sources, computes derived features, runs ML inference to predict maritime hazards in real-time, generates geofenced alerts, and publishes them via MQTT and REST APIs.

## 📋 Table of Contents

1. [Architecture](#architecture)
2. [Quick Start](#quick-start)
3. [Components](#components)
4. [API Documentation](#api-documentation)
5. [Configuration](#configuration)
6. [Training the Model](#training-the-model)
7. [Running Tests](#running-tests)
8. [Demo Simulation](#demo-simulation)
9. [Deployment](#deployment)
10. [Troubleshooting](#troubleshooting)

---

## 🏗️ Architecture

```
Data Sources (OpenWeather, INCOIS)
         ↓
    Fetchers (async)
         ↓
  PostgreSQL + PostGIS + TimescaleDB
         ↓
  Feature Engineering
         ↓
  ML Model (LightGBM)
         ↓
  Alert Engine (geofencing)
         ↓
  MQTT + REST API
```

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)

### 1. Setup

```bash
cd ciacnet-shore
cp .env.example .env
```

### 2. Start Services

```bash
docker-compose up --build
```

Wait for services to start (~1-2 minutes).

### 3. Initialize Database

```bash
make db-init
```

### 4. Train Model

```bash
make train
```

### 5. Test API

```bash
curl http://localhost:8000/health
```

### 6. Run Demo

```bash
python demo/simulate_boats.py
```

---

## 📦 Components

### Data Fetchers (`data_fetchers/`)
- OpenWeatherFetcher: Weather data
- INCOISFetcher: Ocean/wave data (mock)

### Feature Engineering (`features/`)
- Pressure drop (30m)
- Gust ratio
- Wave steepness
- Rolling averages (3h)

### Model Training (`train.py`)
- LightGBM classifier
- Synthetic data generation
- Metrics: AUC, F1

### FastAPI (`api/main.py`)
- `/health` - Health check
- `/predict` - Hazard prediction
- `/alerts` - Alert management
- `/acknowledge` - Alert acknowledgement

### Alert Engine (`alert_engine/`)
- Severity classification (safe/warning/critical)
- Geofencing with PostGIS
- MQTT publishing

### MQTT Client (`mqtt_client.py`)
- Publish alerts to `/ciac/mumbai/alerts/{boat_id}`
- Secure TLS support

---

## 🔌 API Examples

### Health Check
```bash
curl http://localhost:8000/health
```

### Make Prediction
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "timestamp": "2025-11-14T12:00:00Z",
    "lat": 18.95,
    "lon": 72.83,
    "wind_speed": 14.8,
    "gust": 21.5,
    "mslp": 1006.2,
    "wave_hs": 2.9,
    "wave_tp": 6.2
  }'
```

Response:
```json
{
  "hazard_prob": 0.82,
  "label": "critical",
  "explanation": [
    {"feature": "wave_hs", "impact": 0.35},
    {"feature": "gust", "impact": 0.25},
    {"feature": "pressure_drop_30m", "impact": 0.20}
  ]
}
```

### Get Alerts
```bash
curl "http://localhost:8000/alerts?limit=10&offset=0"
```

### Acknowledge Alert
```bash
curl -X POST http://localhost:8000/acknowledge \
  -H "Content-Type: application/json" \
  -d '{"alert_id": 1, "ack_type": "manual"}'
```

---

## ⚙️ Configuration

Environment variables (`.env`):

```bash
# Database
POSTGRES_URL=postgresql://postgres:postgres@postgres:5432/ciac

# MQTT
MQTT_BROKER=mosquitto
MQTT_PORT=1883

# MinIO
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin

# Model
MODEL_PATH=/app/model_registry/model_v1.pkl
MODEL_VERSION=v1

# Alert Thresholds
ALERT_CRITICAL_THRESHOLD=0.7
ALERT_WARNING_THRESHOLD=0.3

# OpenWeather (optional)
OWM_KEY=your_key_here
OWM_MOCK_MODE=true
```

---

## �� Training

### Local Training
```bash
pip install -r requirements.txt
python train.py
```

Outputs:
- `model_registry/model_v1.pkl`
- `model_registry/metrics_v1.json`

### With Docker
```bash
make train
```

---

## 🧪 Tests

```bash
# Run tests
make test

# Or with pytest
pytest tests/ -v --cov=.
```

Test files:
- `tests/test_fetchers.py` - Data ingestion
- `tests/test_features.py` - Feature engineering
- `tests/test_alert_engine.py` - Alert logic
- `tests/test_integration.py` - End-to-end

---

## 🎬 Demo

Simulates 3 boats receiving hazard alerts:

```bash
docker-compose up  # If not already running
python demo/simulate_boats.py
```

Output:
```
=== Safe conditions ===
demo_boat_1: safe (prob=0.18)
demo_boat_2: safe (prob=0.15)

=== Warning conditions ===
demo_boat_1: warning (prob=0.52)

=== Severe weather ===
demo_boat_1: critical (prob=0.88)
Alert received on /ciac/mumbai/alerts/demo_boat_1: {...}
```

---

## 📦 Deployment

### Docker Compose (Dev)
```bash
docker-compose up --build
```

Services:
- `app` - FastAPI (port 8000)
- `postgres` - PostgreSQL (port 5432)
- `mosquitto` - MQTT broker (port 1883)
- `minio` - MinIO (port 9000)

### Kubernetes
```bash
helm install ciacnet ./helm
```

### Docker Swarm
```bash
docker stack deploy -c docker-compose.yml ciacnet
```

---

## 🔧 Troubleshooting

### API Won't Start
```bash
docker-compose logs app
make train  # Retrain model
```

### Database Error
```bash
docker-compose ps postgres
docker-compose down -v
docker-compose up
make db-init
```

### MQTT Issues
```bash
docker-compose logs mosquitto
docker-compose exec app mosquitto_sub -h mosquitto -t "/ciac/mumbai/#"
```

### Bad Predictions
- Check input features match training data
- Retrain with better data
- Verify model: `python -c "import pickle; pickle.load(open('model_registry/model_v1.pkl', 'rb'))"`

---

## 📚 Project Structure

```
ciacnet-shore/
├── api/
│   ├── main.py              # FastAPI app
│   ├── models.py            # Pydantic models
│   └── routes/
│       ├── health.py
│       ├── predict.py
│       └── alerts.py
├── alert_engine/
│   └── __init__.py          # Alert logic
├── data_fetchers/
│   └── __init__.py          # Data sources
├── features/
│   └── feature_engineering.py
├── model_registry/
│   ├── model_v1.pkl
│   └── metrics_v1.json
├── tests/
├── demo/
│   └── simulate_boats.py
├── docker/
│   ├── Dockerfile
│   └── init_db.sql
├── config.py
├── database.py
├── mqtt_client.py
├── train.py
├── docker-compose.yml
├── Makefile
├── requirements.txt
├── pyproject.toml
├── .env.example
└── README.md
```

---

## 🎯 Acceptance Criteria

✓ `docker-compose up --build` starts all services  
✓ API responds on `http://localhost:8000/health`  
✓ `make train` produces `model_registry/model_v1.pkl`  
✓ `python demo/simulate_boats.py` generates alerts  
✓ Alerts published to `/ciac/mumbai/alerts/{boat_id}`  
✓ Predictions work with sample payload  
✓ Unit tests pass with >70% coverage  

---

## 📝 License

MIT

## 🤝 Contributing

1. Create a feature branch
2. Make changes
3. `make test` - Run tests
4. `make format` - Format code
5. `make lint` - Check linting
6. Submit PR

---

## 📞 Support

For issues:
1. Check [Troubleshooting](#troubleshooting)
2. Review logs: `docker-compose logs -f app`
3. Open an issue with reproduction steps

---

**Last Updated:** November 14, 2025

Happy Sailing! ⛵
