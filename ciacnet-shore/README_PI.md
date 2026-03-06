CIAC-Net (Raspberry Pi) — Quick Start

This short guide explains how to run a Raspberry Pi–friendly local stack for the CIAC-Net shore-side MVP.

Notes:
- This Pi configuration uses `postgres:15-alpine` instead of TimescaleDB. Timescale can be added later but official images may not be available on all Pi architectures.
- The API and other services are the same as the main repository, but some heavy components (Timescale extensions) are omitted for the Pi MVP.

Start the stack on a Raspberry Pi (or any Linux machine):

```bash
# From repository root
docker compose -f docker-compose.pi.yml up --build -d

# Follow logs for the app service
docker compose -f docker-compose.pi.yml logs -f app
```

Access the API at `http://<pi-ip>:8000` and the docs at `/docs`.

Demo and dashboard
------------------

1. Start the Pi stack:

```bash
docker compose -f docker-compose.pi.yml up --build -d
```

2. Wait until the `app` container is healthy. View logs:

```bash
docker compose -f docker-compose.pi.yml logs -f app
```

3. Open the dashboard in a browser at:

	- `http://<pi-ip>:8000/dashboard`

	The dashboard connects to a WebSocket at `/ws/boats` and will log incoming uplinks.

4. Send a demo uplink to the API (from your workstation or on the Pi):

```bash
# using curl
curl -X POST http://<pi-ip>:8000/demo/uplink -H 'Content-Type: application/json' -d '{"device_id":"demo_boat_1","gps_lat":18.95,"gps_lon":72.83}'

# or use the provided script (from repo root):
PYTHONPATH=. python3 scripts/send_demo_uplink.py
```

5. The dashboard will receive and display the uplink. The message is also persisted to Postgres (table `uplinks`) for demo runs.

Notes and troubleshooting
------------------------
- If you run locally without Docker, ensure dependencies are installed in a virtual environment and run `uvicorn api.main:app`.
- If the app fails to start due to missing Python packages, build and run via Docker as shown above.
- For production or multi-node deployment, replace the quick `Base.metadata.create_all` DB init with proper Alembic migrations.

Additional utilities
--------------------

- Export model to ONNX (optional):

	```bash
	# from repo root
	PYTHONPATH=. python3 scripts/export_to_onnx.py
	```

- Use an API key for demo endpoints:

	```bash
	# set a demo API key for the demo endpoints
	export DEMO_API_KEY=supersecret
	docker compose -f docker-compose.pi.yml up --build -d
	# then include header x-api-key: supersecret when calling /demo/uplink
	```


If you want to run on Raspberry Pi OS and build ARM images locally, consider enabling Docker Buildx and building multi-arch images.

To tear down:

```bash
docker compose -f docker-compose.pi.yml down -v
```

Troubleshooting:
- If the `app` build fails on Pi due to binary wheels, try building in a multi-stage build or using a builder machine with `docker buildx` and pushing a prebuilt image to a registry.
