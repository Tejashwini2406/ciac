.PHONY: help build up down logs test train clean lint format

help:
	@echo "CIAC-Net Shore-side Development Commands"
	@echo "========================================"
	@echo "make build        - Build Docker images"
	@echo "make up           - Start all services (docker-compose up)"
	@echo "make down         - Stop all services"
	@echo "make logs         - Tail logs from all services"
	@echo "make test         - Run unit and integration tests"
	@echo "make train        - Train the ML model"
	@echo "make clean        - Remove containers, volumes, and build artifacts"
	@echo "make lint         - Run code linters (flake8)"
	@echo "make format       - Format code with black"
	@echo "make db-init      - Initialize database schema"
	@echo "make demo         - Run the demo simulation script"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Waiting for services to start..."
	@sleep 5
	@echo "Services started. API available at http://localhost:8000"

down:
	docker-compose down

logs:
	docker-compose logs -f

test:
	pytest tests/ -v --cov=. --cov-report=html

train:
	python train.py

lint:
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=100 --statistics

format:
	black . --line-length=100

db-init:
	docker-compose exec postgres psql -U postgres -d ciac -f /docker-entrypoint-initdb.d/init_db.sql

demo:
	python demo/simulate_boats.py

ps:
	docker-compose ps

shell-app:
	docker-compose exec app bash

shell-db:
	docker-compose exec postgres psql -U postgres -d ciac
