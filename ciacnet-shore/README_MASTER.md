# CIAC-Net Shore — Real-Time Maritime Hazard Monitoring

**CIAC-Net** is a complete software system for monitoring fishing vessels and maritime traffic, predicting hazards in real time, and alerting crews with AI-driven insights.

**This repository contains the shore-side software** — the gateway, edge AI, and dashboard backend that ingests boat data, runs inference, and broadcasts alerts.

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [Architecture](#architecture)
3. [Features](#features)
4. [System Components](#system-components)
5. [Running the Demo](#running-the-demo)
6. [Raspberry Pi Deployment](#raspberry-pi-deployment)
7. [Configuration](#configuration)
8. [API Endpoints](#api-endpoints)
9. [Development & Testing](#development--testing)
10. [Production Considerations](#production-considerations)

---

## 🚀 Quick Start

### Docker (Recommended)

```bash
# Clone and cd into the repository
git clone <repo-url> ciacnet-shore
cd ciacnet-shore

# Start the stack
docker compose -f docker-compose.pi.yml up --build -d

# Wait for all containers to be healthy
docker compose -f docker-compose.pi.yml ps

# Open the dashboard
open http://localhost:8000/dashboard  # macOS
# or xdg-open http://localhost:8000/dashboard  # Linux
# or browse to http://localhost:8000/dashboard  # Windows/browser
```

### Local Python (No Docker)

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Ensure PostgreSQL and MQTT are running (locally or via Docker)
# Then run the API
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

---

## 🏗️ Architecture

### High-Level System

```
Boat (GPS + Weather)
    │ LoRa
    ▼
Gateway (ChirpStack)
    │ MQTT
    ▼
FastAPI Backend
├─ Listener (MQTT consumer)
├─ AI Model (inference)
├─ Persistence (PostgreSQL)
└─ Dashboard (WebSocket → Leaflet map)
```

### Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| API Framework | FastAPI | REST endpoints, WebSocket, health checks |
| Message Queue | MQTT (Mosquitto) | Real-time sensor uplinks |
| Database | PostgreSQL (+ Alembic) | Uplink persistence, alerts, device config |
| AI/ML | LightGBM / ONNX | Hazard prediction, explainability |
| Dashboard | Leaflet.js | Interactive live map |
| Container | Docker / Docker Compose | Reproducible deployments |
| Hardware | Raspberry Pi 4+ | Edge computing, local inference |

---

## ✨ Features

### Core
- ✅ **Real-time data ingestion** via MQTT from LoRa gateways
- ✅ **Live dashboard** with Leaflet map and boat position markers
- ✅ **AI-driven hazard prediction** (wind, waves, pressure trends)
- ✅ **Explainable inference** (feature importance breakdown)
- ✅ **Data persistence** to PostgreSQL for audit and analysis
- ✅ **WebSocket streaming** for <1s message delivery
- ✅ **Raspberry Pi native** (ARM-compatible Docker images, lightweight)

### Security
- 🔐 **API Key authentication** for demo endpoints
- 🔐 **JWT support** (can be enabled for production)
- 🔐 **CORS middleware** for web dashboard
- 🔐 **HTTPS-ready** (configure in production)

### DevOps
- 🐳 **Docker Compose** for local/Pi deployment
- 📊 **Prometheus metrics** exposed at `/metrics`
- 📝 **Structured logging** (JSON format optional)
- 🔄 **Alembic migrations** for schema versioning

---

## 🔧 System Components

### 1. API Server (`api/main.py`)

FastAPI application with routes:

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Root endpoint (status) |
| `/health` | GET | Health check |
| `/docs` | GET | Swagger UI |
| `/dashboard` | GET | Live dashboard HTML |
| `/ws/boats` | WS | WebSocket for uplink stream |
| `/predict` | POST | Run hazard prediction |
| `/demo/uplink` | POST | Inject demo uplinks |
| `/alerts` | GET | List recent alerts |
| `/metrics` | GET | Prometheus metrics |

### 2. MQTT Listener (`api/mqtt_listener.py`)

Subscribes to `{mqtt_topic_prefix}/uplink/#`, consumes messages, and:
- Enqueues into async queue
- Persists to PostgreSQL (`uplinks` table)
- Broadcasts to WebSocket clients

### 3. Database Models (`api/db_models.py`)

ORM using SQLAlchemy:
- `Uplink` — incoming sensor messages
- (Future: `Alert`, `Device`, `Route`)

### 4. Dashboard (`api/static/dashboard.html`)

Interactive Leaflet map showing:
- Live boat markers (orange circles)
- Marker clustering
- Clickable popups with boat details
- WebSocket log panel

### 5. AI Model Inference (`api/routes/predict.py`)

Loads a pickled LightGBM model (or ONNX) and:
- Takes weather/sea-state features
- Outputs hazard probability + explanation
- Returns `{hazard_prob, label, explanation, timestamp}`

### 6. Demo Utilities

- `scripts/send_demo_uplink.py` — POST sample uplinks to API
- `scripts/smoke_predict.py` — Test model loading
- `scripts/export_to_onnx.py` — Convert to ONNX format

---

## 🎬 Running the Demo

### Scenario 1: Quick 5-Minute Demo

```bash
# 1. Start stack
docker compose -f docker-compose.pi.yml up --build -d
docker compose -f docker-compose.pi.yml logs -f app

# 2. Open dashboard (wait for app to be healthy)
open http://localhost:8000/dashboard

# 3. Send sample uplinks (in another terminal)
PYTHONPATH=. python3 scripts/send_demo_uplink.py

# 4. Watch dashboard update with markers
```

### Scenario 2: Test with curl

```bash
# Send a single uplink
curl -X POST http://localhost:8000/demo/uplink \
  -H 'Content-Type: application/json' \
  -d '{
    "device_id": "demo_boat_1",
    "gps_lat": 18.95,
    "gps_lon": 72.83,
    "wind_speed": 15.0,
    "battery_level": 87
  }'

# Check dashboard logs for "Uplink received from demo_boat_1"
```

### Scenario 3: Run Inference

```bash
curl -X POST http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "wind_speed": 20.0,
    "gust": 30.0,
    "mslp": 998.0,
    "wave_hs": 3.5,
    "wave_tp": 8.0,
    "pressure_drop_30m": -2.5,
    "gust_ratio": 1.5,
    "wave_steepness": 0.15,
    "rolling_mean_wind_3h": 18.0,
    "rolling_mean_mslp_3h": 1002.0
  }'
```

Response:
```json
{
  "hazard_prob": 0.68,
  "label": "warning",
  "explanation": [
    {"feature": "wave_hs", "impact": 0.35},
    {"feature": "gust", "impact": 0.25},
    {"feature": "pressure_drop_30m", "impact": 0.20}
  ],
  "timestamp": "2025-11-14T10:00:00"
}
```

---

## 🍓 Raspberry Pi Deployment

### Hardware Requirements
- **Raspberry Pi 4** (4GB+ RAM recommended) or **Pi 5**
- **Raspberry Pi OS** (Bullseye or later) or **Ubuntu for ARM**
- **Docker** and **Docker Compose**
- **Optional:** LoRa HAT + GPS module

### Setup on Pi

```bash
# SSH into Pi
ssh pi@<pi-ip>

# Install Docker (if not already installed)
curl -sSL https://get.docker.com | sh
sudo usermod -aG docker pi

# Clone repo
git clone <repo-url> ciacnet-shore
cd ciacnet-shore

# Start the stack
docker compose -f docker-compose.pi.yml up --build -d

# Check status
docker compose -f docker-compose.pi.yml ps

# View logs
docker compose -f docker-compose.pi.yml logs -f app
```

### Pi-Specific Notes

- **Image size:** Alpine-based PostgreSQL and Mosquitto keep footprint under 1 GB
- **CPU usage:** Typically <50% on Pi 4 with 3 boats streaming data
- **Memory:** Starts at ~400 MB; grows with uplink history
- **Storage:** ~5 GB for full Docker images; add 1–10 GB for PostgreSQL depending on retention

### Offline Mode

CIAC-Net works entirely offline once running. Only internet needed for:
- Initial image pulls (docker.io)
- OpenStreetMap tiles (can use offline MBTiles alternative)
- External weather APIs (optional; demo uses synthetic data)

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file or export:

```bash
# Database
POSTGRES_URL=postgresql://postgres:postgres@localhost:5432/ciac
POSTGRES_ECHO=false

# MQTT
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_TOPIC_PREFIX=/ciac/mumbai

# API
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Model
MODEL_PATH=/app/model_registry/model_v1.pkl

# Security (optional)
DEMO_API_KEY=optional-api-key
JWT_SECRET_KEY=your-jwt-secret
DEMO_MODE=true  # set to false to enforce auth

# Logging
LOG_LEVEL=INFO
```

### Docker Compose Customization

Edit `docker-compose.pi.yml`:

```yaml
# To expose on network interface other than localhost
services:
  app:
    ports:
      - "0.0.0.0:8000:8000"  # All interfaces

# To use a different PostgreSQL image
  postgres:
    image: postgres:15-alpine  # or timescale/timescaledb:latest-pg15
```

---

## 📡 API Endpoints

### Health & Status

```bash
GET /health
# Response:
# {
#   "status": "healthy",
#   "database": "connected",
#   "mqtt": "healthy",
#   "model": "loaded"
# }
```

### Inference

```bash
POST /predict
# Request:
# {
#   "wind_speed": float,
#   "gust": float,
#   "mslp": float,
#   "wave_hs": float,
#   "wave_tp": float,
#   ... (see api/models.py for all fields)
# }
# Response:
# {
#   "hazard_prob": 0.0–1.0,
#   "label": "safe" | "warning" | "critical",
#   "explanation": [...],
#   "timestamp": "ISO8601"
# }
```

### Demo (Testing)

```bash
POST /demo/uplink
# Request:
# {
#   "device_id": str,
#   "gps_lat": float,
#   "gps_lon": float,
#   "wind_speed": float (optional),
#   ...
# }
# Response: { "published": true }

# Requires header (if DEMO_API_KEY is set):
# x-api-key: <your-api-key>
```

### WebSocket

```
WS /ws/boats
# Receives JSON messages as uplinks are published:
# {
#   "topic": "/ciac/mumbai/uplink/...",
#   "payload": { "device_id": "...", "gps_lat": ..., ... }
# }
```

---

## 🧪 Development & Testing

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run all tests
pytest tests/

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_predict.py -v
```

### Smoke Test (Quick Check)

```bash
PYTHONPATH=. python3 scripts/smoke_predict.py
# Output: Model prediction for sample features: [0.45]
```

### Local Development

```bash
# 1. Create venv
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dev dependencies
pip install -r requirements.txt
pip install black flake8 mypy

# 3. Format code
black api/ tests/

# 4. Lint
flake8 api/ --max-line-length=100

# 5. Type check
mypy api/

# 6. Run API in reload mode
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🚢 Production Considerations

### Database
- **Use TimescaleDB** for time-series optimization (instead of plain PostgreSQL)
- **Run migrations with Alembic:** `alembic upgrade head`
- **Backup regularly:** `pg_dump ciac > backup.sql`
- **Monitor:** Setup pg_stat_statements, slow query logs

### Scaling
- **Horizontal:** Deploy multiple API instances behind a load balancer (nginx, HAProxy)
- **Vertical:** Increase PostgreSQL shared_buffers, work_mem
- **Sharding:** If >100k uplinks/hour, partition data by device_id or time range

### Security
- **Enable HTTPS** (SSL/TLS certificates; use Let's Encrypt)
- **Enable authentication** (set DEMO_MODE=false, use JWT or OAuth2)
- **Use secrets manager** (AWS Secrets Manager, HashiCorp Vault)
- **Network isolation** (place MQTT broker on private network)
- **Rate limiting** (add middleware or use reverse proxy)

### Monitoring
- **Prometheus metrics:** Scrape `/metrics` endpoint
- **Grafana dashboards** for visualization
- **ELK Stack** for log aggregation (optional)
- **Alert rules** (e.g., API latency >500ms, PostgreSQL connections >80)

### Deployment
- **Kubernetes:** Build a Helm chart for multi-node deployments
- **CI/CD:** Add GitHub Actions / GitLab CI to run tests, lint, and build images
- **Image registry:** Push to Docker Hub, ECR, or private registry
- **Zero-downtime:** Use rolling updates with health checks

---

## 📚 Documentation

- **`DEMO.md`** — Step-by-step demo walkthrough with examples
- **`README_PI.md`** — Raspberry Pi-specific setup and notes
- **`VIDEO_SCRIPT.md`** — Recording script for a demo video
- **`api/models.py`** — Pydantic request/response schemas
- **API Docs:** http://localhost:8000/docs (auto-generated Swagger UI)

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit changes: `git commit -am 'Add my feature'`
4. Push to branch: `git push origin feature/my-feature`
5. Open a pull request

---

## 📄 License

This project is licensed under the MIT License — see `LICENSE` file for details.

---

## 🆘 Support

- **Issues:** GitHub Issues
- **Docs:** README.md, DEMO.md, VIDEO_SCRIPT.md
- **API:** http://localhost:8000/docs (auto-generated)

---

## 🎯 Roadmap

### Phase 1 (MVP — Done ✓)
- ✅ MQTT listener
- ✅ FastAPI backend
- ✅ WebSocket dashboard
- ✅ Inference endpoint
- ✅ PostgreSQL persistence
- ✅ Raspberry Pi support

### Phase 2 (In Progress)
- 🔄 ONNX export & inference
- 🔄 Alembic migrations
- 🔄 JWT authentication
- 🔄 Real-world model training

### Phase 3 (Planned)
- 📋 Advanced UI (marker clustering, route prediction, hazard zones)
- 📋 Cloud integration (AWS, GCP)
- 📋 Mobile app (React Native)
- 📋 Real LoRa integration testing
- 📋 OTA firmware updates
- 📋 Multi-language alert generation

---

**Built with ❤️ for maritime safety.**
