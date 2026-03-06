"""Video demo script for CIAC-Net shore system."""
# CIAC-Net Shore Demo Video Script (5 minutes)

## Scene 1: Introduction (0:00–0:30)

**Narration:**
"This is CIAC-Net Shore—a real-time maritime hazard monitoring system running on Raspberry Pi.
It ingests boat GPS and weather data, runs AI inference to predict hazards, and displays live
boat positions on an interactive map. Let me show you how it works."

**Visual:**
- Show the repo structure on terminal
- Quick `docker compose up` command

---

## Scene 2: System Startup (0:30–1:00)

**Narration:**
"We start the system with a single Docker Compose command. It brings up PostgreSQL for data,
MQTT for message streaming, and the FastAPI backend with AI inference."

**Commands to show:**
```bash
docker compose -f docker-compose.pi.yml up --build -d
docker compose -f docker-compose.pi.yml logs -f app
```

**Visual:**
- Show containers starting
- Highlight the log: "app | Uvicorn running on 0.0.0.0:8000"

---

## Scene 3: Dashboard (1:00–2:30)

**Narration:**
"The dashboard is a live web interface showing boat positions on a map. It connects via WebSocket
to receive real-time uplinks from our MQTT listener."

**Visual:**
- Open browser: `http://localhost:8000/dashboard`
- Show the Leaflet map with OpenStreetMap tiles
- Show the log section at the bottom

**Caption:**
- "Dashboard endpoint: /dashboard"
- "WebSocket connection: ws://localhost:8000/ws/boats"

---

## Scene 4: Send Demo Uplinks (2:30–4:00)

**Narration:**
"Now, let's simulate boats sending data. We'll use our demo script to post uplinks to the API.
Each uplink goes to MQTT, is persisted to the database, and broadcast live to the dashboard."

**Visual (split screen: terminal + browser)**

**Terminal:**
```bash
PYTHONPATH=. python3 scripts/send_demo_uplink.py
```

**Browser (dashboard):**
- Watch markers appear on the map
- Show log: "Uplink received from demo_boat_1"
- Click a marker to show boat details in popup

**Caption:**
- "Simulating 3 boats near Mumbai Port"
- "GPS: (18.95, 72.83), (19.02, 72.85), (19.05, 72.88)"

---

## Scene 5: API Inference (4:00–4:30)

**Narration:**
"The API also runs hazard prediction. Send weather and sea state data, get a risk score
and explanation of which factors matter most."

**Terminal:**
```bash
curl -X POST http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{
    "wind_speed": 18.0,
    "gust": 28.0,
    "mslp": 1000.0,
    "wave_hs": 3.2,
    "wave_tp": 8.0
  }'
```

**Response shown:**
```json
{
  "hazard_prob": 0.68,
  "label": "warning",
  "explanation": [
    {"feature": "wave_hs", "impact": 0.35},
    {"feature": "gust", "impact": 0.25}
  ]
}
```

**Caption:**
- "AI Model: Lightweight LightGBM (compatible with Pi)"
- "Explanation: SHAP-like importance breakdown"

---

## Scene 6: Data Persistence (4:30–4:45)

**Narration:**
"All uplinks are stored in PostgreSQL for later analysis and audit trails."

**Terminal:**
```bash
docker compose -f docker-compose.pi.yml exec app psql -U postgres -d ciac \
  -c "SELECT COUNT(*) as uplink_count FROM uplinks;"
```

**Output:**
```
uplink_count
─────────────
           3
```

**Caption:**
- "Uplinks table: topic, payload, timestamp"
- "Built-in persistence for regulatory compliance"

---

## Scene 7: Raspberry Pi Deployment (4:45–5:00)

**Narration:**
"The entire system runs on Raspberry Pi OS with Docker. We use lightweight images and ARM-compatible
packages so it works on Pi 4 and above. No cloud required—all processing is local."

**Visual (or voiceover with text):**
- "Features for Pi:"
- "✓ Alpine-based Docker images (small footprint)"
- "✓ CPU-only ONNX Runtime (no GPU needed)"
- "✓ Async Python for efficient resource use"
- "✓ Offline mode: runs without internet"

**Final caption:**
"CIAC-Net Shore: Real-time maritime intelligence, powered by Raspberry Pi."

---

## Recording Tips

- **Duration:** 5 minutes
- **Resolution:** 1080p or 4K
- **Audio:** Clear narration, soft background music (optional)
- **Tools:** OBS Studio (free, cross-platform)

### OBS Setup
1. **Sources:**
   - Terminal (left half)
   - Browser (right half)
   - Text overlay for captions

2. **Audio:**
   - Narration track (primary)
   - System audio (low volume)
   - Background music (very low, fade out at end)

3. **Transitions:**
   - Fade between scenes (1–2 seconds)
   - Smooth zoom on map markers

---

## Talking Points

- **Edge AI:** Run inference locally; no cloud latency
- **Real-time:** WebSocket for <1s message delivery
- **Resilient:** Works offline; MQTT handles retries
- **Scalable:** Add more boats; system adapts
- **Cost-effective:** Raspberry Pi is ~$50; no subscription
- **Open-source:** Deployed on standard stacks (FastAPI, PostgreSQL, Docker)

---

## Q&A Section (if recording with audience)

- **Q: Does this work without internet?**
  A: Yes! MQTT and the web dashboard work locally. Only cloud integrations (weather APIs, etc.) need internet.

- **Q: Can I use a real LoRa gateway?**
  A: Absolutely. Connect your ChirpStack or Semtech gateway to the MQTT broker on the same port.

- **Q: What about multiple Raspberry Pis?**
  A: Deploy the same stack on each Pi or use one central Pi as a hub with multiple edge gateways.

- **Q: How do I add my own AI models?**
  A: Train a model, export to ONNX or pickle, and update the model path in config.

---

## End Frame

**Text:**
```
CIAC-Net Shore
Real-time maritime hazard monitoring
Raspberry Pi • FastAPI • MQTT • PostgreSQL

GitHub: <repo-url>
Docs: README.md / DEMO.md
Demo API: http://localhost:8000/docs
```

**Background:** Dashboard screenshot with several boat markers

---

**Total production time:** ~30–45 minutes (including setup, recording, and editing)
