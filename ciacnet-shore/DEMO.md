"""Polished DEMO.md with step-by-step instructions and architecture overview."""
# CIAC-Net Shore Demo Guide

## Quick Start (5 minutes)

This guide walks you through running the CIAC-Net shore-side system locally or on a Raspberry Pi, sending simulated boat uplinks, and viewing them live on the dashboard.

### Prerequisites
- **Docker and Docker Compose** installed (or Python 3.11+ with dependencies)
- **Internet connection** (for CDN-hosted Leaflet/map tiles)
- **curl** or similar HTTP client (for testing endpoints)

### Option A: Docker (Recommended)

**1. Start the system**

```bash
cd /path/to/ciacnet-shore
docker compose -f docker-compose.pi.yml up --build -d
```

Check logs to ensure all services start:
```bash
docker compose -f docker-compose.pi.yml logs -f app
```

Wait for:
```
✓ postgres (healthy)
✓ mosquitto (healthy)
✓ minio (healthy)
✓ app (healthy)
```

**2. Open the dashboard**

In your browser, go to:
```
http://localhost:8000/dashboard
```

You should see:
- A map centered on Mumbai Port
- A WebSocket connection log at the bottom
- Message "Connected to WS"

**3. Send sample uplinks**

In a new terminal, run the demo script:
```bash
PYTHONPATH=. python3 scripts/send_demo_uplink.py
```

Or use `curl`:
```bash
curl -X POST http://localhost:8000/demo/uplink \
  -H 'Content-Type: application/json' \
  -d '{
    "device_id": "demo_boat_1",
    "gps_lat": 18.95,
    "gps_lon": 72.83,
    "wind_speed": 12.0,
    "battery_level": 85
  }'
```

**Expected result on dashboard:**
- Orange circle markers appear on the map
- Log shows "Uplink received from demo_boat_1"
- Click markers to see boat details in popup

**4. Tear down**
```bash
docker compose -f docker-compose.pi.yml down -v
```

---

### Option B: Local Python (No Docker)

**1. Create virtual environment**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Start PostgreSQL, MQTT, and MinIO separately**

You can use Docker for just these:
```bash
docker run -d --name pg -p 5432:5432 \
  -e POSTGRES_DB=ciac \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  postgres:15-alpine

docker run -d --name mqtt -p 1883:1883 eclipse-mosquitto:2.0
```

Or install PostgreSQL and Mosquitto natively.

**3. Run the API**
```bash
export POSTGRES_URL="postgresql://postgres:postgres@localhost:5432/ciac"
export MQTT_BROKER="localhost"
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

**4. Follow steps 2–3 from Option A**

---

## Advanced: Authentication

### Using API Key
```bash
export DEMO_API_KEY=supersecret

# Send uplink with API key
curl -X POST http://localhost:8000/demo/uplink \
  -H 'Content-Type: application/json' \
  -H 'x-api-key: supersecret' \
  -d '{"device_id":"boat_2","gps_lat":19.0,"gps_lon":72.85}'
```

### Using JWT (Production-like)
```bash
export JWT_SECRET_KEY=your-secret-key
export DEMO_MODE=false  # enforce auth

# Get a token
curl -X POST http://localhost:8000/auth/token \
  -H 'Content-Type: application/json' \
  -d '{"username":"test","password":"test"}' > token.json

TOKEN=$(jq -r '.access_token' token.json)

# Send uplink with token
curl -X POST http://localhost:8000/demo/uplink \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"device_id":"boat_3","gps_lat":19.05,"gps_lon":72.88}'
```

---

## Testing the Full Pipeline

### 1. Send Multiple Uplinks (Cluster Test)
```bash
for i in {1..10}; do
  curl -X POST http://localhost:8000/demo/uplink \
    -H 'Content-Type: application/json' \
    -d "{\"device_id\":\"boat_$i\",\"gps_lat\":$((18 + i / 100.0)),\"gps_lon\":72.85}"
done
```

Dashboard should show:
- Multiple markers cluster together
- Clicking cluster zooms and expands markers

### 2. Check Persistence
```bash
# Query uplinks table
docker exec ciac-postgres-pi psql -U postgres -d ciac -c "SELECT COUNT(*) FROM uplinks;"
```

### 3. View API Docs
```
http://localhost:8000/docs
```

Explore endpoints:
- GET `/health` — System health
- POST `/demo/uplink` — Send uplink
- POST `/predict` — Run inference
- GET `/dashboard` — Live map dashboard
- WS `/ws/boats` — WebSocket stream

---

## Model Inference

### Using Dummy Model (default)
The API comes with a lightweight pickle-based dummy model. Predictions are deterministic.

### Export to ONNX (optional)
```bash
PYTHONPATH=. python3 scripts/export_to_onnx.py
```

Requires `skl2onnx`:
```bash
pip install skl2onnx onnxruntime
```

### Run Inference
```bash
curl -X POST http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "timestamp": "2025-11-14T10:00:00",
    "lat": 18.95,
    "lon": 72.83,
    "wind_speed": 15.0,
    "gust": 20.0,
    "mslp": 1005.0,
    "wave_hs": 2.5,
    "wave_tp": 7.0
  }'
```

Response:
```json
{
  "hazard_prob": 0.45,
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

## Raspberry Pi Deployment

### Build and Run on Raspberry Pi OS

```bash
# SSH into Pi
ssh pi@<pi-ip>

# Clone repo and cd into it
git clone <repo-url> ciacnet-shore
cd ciacnet-shore

# Start the Pi-friendly stack
docker compose -f docker-compose.pi.yml up --build -d

# Check status
docker compose -f docker-compose.pi.yml ps
```

### Lightweight ONNX Runtime on Pi
```bash
pip install onnxruntime-arm
```

Then use the exported ONNX model for faster CPU inference on edge.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Boat (LoRa Device)                     │
│   GPS, Wind, Battery, Manual Hazard Input               │
└────────────────────┬────────────────────────────────────┘
                     │ LoRa Uplink
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   LoRa Gateway                           │
│           (ChirpStack / Semtech Packet Forwarder)       │
└────────────────────┬────────────────────────────────────┘
                     │ MQTT
                     ▼
┌─────────────────────────────────────────────────────────┐
│             MQTT Broker (Mosquitto)                      │
│               (uplink topic stream)                      │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
    FastAPI      MQTT        WebSocket
    Backend      Listener     Manager
      │
      ├─→ Persistence (PostgreSQL)
      ├─→ AI Model Inference
      ├─→ Live Dashboard (HTML + Leaflet)
      └─→ REST API for external systems
```

**Data Flow:**
1. Boat sends GPS, wind, battery via LoRa
2. Gateway forwards to MQTT (`/ciac/mumbai/uplink/#`)
3. FastAPI listener consumes MQTT messages
4. Messages persist to PostgreSQL (`uplinks` table)
5. WebSocket manager broadcasts to dashboard
6. Dashboard renders live boat markers on map

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `app` container fails to start | Check logs: `docker compose logs app`. Missing Python package? Install via `pip install -r requirements.txt` in the image or update `Dockerfile`. |
| Dashboard shows no markers | Ensure MQTT listener is running: `docker compose logs app \| grep "MQTT listener"`. Check `/dashboard` network tab for WS connection. |
| Uplinks don't appear in database | Verify PostgreSQL is healthy: `docker compose logs postgres`. Run `docker compose exec app psql ... -c "SELECT COUNT(*) FROM uplinks;"` |
| Can't reach API on Pi IP | Ensure firewall allows port 8000. Test with `curl http://<pi-ip>:8000/health`. |
| Leaflet map not loading tiles | Check internet connectivity. If offline, use local OSM tiles. |

---

## Next Steps

### For Development
- Integrate real LoRa gateway (ChirpStack server)
- Train models on real AIS/weather data
- Add authentication (OAuth2, JWT)
- Deploy to cloud (AWS, GCP, Kubernetes)

### For Raspberry Pi Production
- Use `onnxruntime-arm` for efficient inference
- Monitor resource usage (CPU, memory, disk)
- Set up log rotation and retention
- Use systemd or Docker restart policies for auto-recovery

---

## Contact & Support

For questions or issues with CIAC-Net, refer to the main README.md in the repository.
