#!/bin/bash
# CIAC-Net Shore - Command Reference
# Quick reference for common tasks

echo "
╔══════════════════════════════════════════════════════════════╗
║           CIAC-Net Shore - Command Reference                ║
║                    November 14, 2025                        ║
╚══════════════════════════════════════════════════════════════╝

📦 SETUP & INITIALIZATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  cp .env.example .env              Create environment config
  make build                        Build Docker images
  make up                           Start all services
  make down                         Stop all services
  make db-init                      Initialize database schema
  ./quickstart.sh                   Automated setup (recommended)

🧠 MODEL & TRAINING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  make train                        Train ML model
  python train.py                   Train locally (requires deps)
  ls -la model_registry/            View trained models

📊 API & TESTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  curl http://localhost:8000/health         Check API status
  curl http://localhost:8000/docs           View Swagger docs
  make test                                 Run unit tests
  pytest tests/ -v                          Detailed test output
  pytest tests/ --cov=. --cov-report=html   Coverage report

🎬 DEMO & SIMULATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  make demo                         Run boat simulation
  python demo/simulate_boats.py     Run demo (requires docker-compose up)

🔍 DEBUGGING & LOGS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  make logs                         Tail all service logs
  docker-compose logs app           App logs only
  docker-compose logs postgres      Database logs
  docker-compose logs mosquitto     MQTT logs
  docker-compose ps                 Show service status
  make ps                           Same as above

💻 DEVELOPMENT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  make lint                         Check code style (flake8)
  make format                       Format code (black)
  make shell-app                    Interactive shell in app container
  make shell-db                     psql shell in postgres container

📡 MQTT & ALERTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  mosquitto_sub -h localhost -t '/ciac/mumbai/#'    Listen for alerts
  mosquitto_pub -h localhost -t /test -m 'test'     Send test message

🌐 SERVICE URLS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  FastAPI                http://localhost:8000
  Swagger Docs          http://localhost:8000/docs
  ReDoc                 http://localhost:8000/redoc
  PostgreSQL            localhost:5432 (user: postgres, pass: postgres)
  MinIO                 http://localhost:9000 (user: minioadmin)
  MQTT                  localhost:1883

🔗 API EXAMPLES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Health Check:
  curl http://localhost:8000/health

  Prediction:
  curl -X POST http://localhost:8000/predict \\
    -H 'Content-Type: application/json' \\
    -d '{
      \"lat\": 18.95,
      \"lon\": 72.83,
      \"wind_speed\": 14.8,
      \"gust\": 21.5,
      \"mslp\": 1006.2,
      \"wave_hs\": 2.9,
      \"wave_tp\": 6.2
    }'

  List Alerts:
  curl 'http://localhost:8000/alerts?limit=10'

  Acknowledge Alert:
  curl -X POST http://localhost:8000/acknowledge \\
    -H 'Content-Type: application/json' \\
    -d '{\"alert_id\": 1, \"ack_type\": \"manual\"}'

⚙️  ENVIRONMENT VARIABLES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  POSTGRES_URL                  PostgreSQL connection string
  MQTT_BROKER                   MQTT broker hostname
  MQTT_PORT                     MQTT broker port (default: 1883)
  ALERT_CRITICAL_THRESHOLD      Hazard prob for critical (default: 0.7)
  ALERT_WARNING_THRESHOLD       Hazard prob for warning (default: 0.3)
  MODEL_PATH                    Path to trained model
  OWM_MOCK_MODE                 Use mock weather data (default: true)
  LOG_LEVEL                     Logging level (default: INFO)

🚨 EMERGENCY COMMANDS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  docker-compose down -v        Stop and remove all data
  docker-compose restart        Restart all services
  docker system prune           Clean up Docker resources
  make clean                    Remove containers and volumes

📚 DOCUMENTATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  README.md                     User guide and API documentation
  DEPLOYMENT.md                 Build summary and architecture
  model_registry/README.md      Model training and versioning
  .env.example                  Configuration template
  docker-compose.yml            Service definitions
  Makefile                      Development commands

💡 TIPS & TRICKS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • Use 'make help' to see all available commands
  • Check 'docker-compose ps' for service health status
  • View API docs at http://localhost:8000/docs while running
  • Use '--cov' flag with pytest for coverage reports
  • Keep .env file in sync with .env.example for new variables
  • Run 'make format' before committing code
  • Check docker-compose logs when services fail to start

🆘 GETTING HELP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  1. Check README.md for comprehensive documentation
  2. Review DEPLOYMENT.md for architecture and setup details
  3. Check docker-compose logs for error messages
  4. Verify .env configuration against .env.example
  5. Ensure Docker and Docker Compose are up to date

═══════════════════════════════════════════════════════════════
            Happy Sailing! ⛵
═══════════════════════════════════════════════════════════════
"
