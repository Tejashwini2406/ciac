#!/bin/bash
# CIAC-Net Shore - Quick Start Script
# This script sets up and runs the complete system

set -e

echo "🚢 CIAC-Net Shore - Quick Start"
echo "================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Step 1: Check prerequisites
echo -e "${BLUE}Step 1: Checking prerequisites...${NC}"
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker."
    exit 1
fi
echo -e "${GREEN}✓ Docker found${NC}"

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose."
    exit 1
fi
echo -e "${GREEN}✓ Docker Compose found${NC}"

# Step 2: Setup environment
echo ""
echo -e "${BLUE}Step 2: Setting up environment...${NC}"
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env from .env.example${NC}"
else
    echo -e "${GREEN}✓ .env already exists${NC}"
fi

# Step 3: Build and start services
echo ""
echo -e "${BLUE}Step 3: Building and starting services...${NC}"
docker-compose build --quiet
echo -e "${GREEN}✓ Docker images built${NC}"

docker-compose up -d
echo -e "${GREEN}✓ Services started${NC}"

# Step 4: Wait for services to be healthy
echo ""
echo -e "${BLUE}Step 4: Waiting for services to be healthy...${NC}"
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; then
        echo -e "${GREEN}✓ PostgreSQL is ready${NC}"
        break
    fi
    attempt=$((attempt+1))
    echo "Waiting for PostgreSQL... ($attempt/$max_attempts)"
    sleep 2
done

sleep 5

# Step 5: Initialize database
echo ""
echo -e "${BLUE}Step 5: Initializing database...${NC}"
docker-compose exec -T postgres psql -U postgres -d ciac -f /docker-entrypoint-initdb.d/init_db.sql > /dev/null 2>&1
echo -e "${GREEN}✓ Database initialized${NC}"

# Step 6: Train model
echo ""
echo -e "${BLUE}Step 6: Training ML model...${NC}"
docker-compose exec -T app python train.py > /dev/null 2>&1
echo -e "${GREEN}✓ Model trained and saved${NC}"

# Step 7: Test API
echo ""
echo -e "${BLUE}Step 7: Testing API health...${NC}"
sleep 2
response=$(curl -s http://localhost:8000/health || echo "")
if echo "$response" | grep -q "healthy"; then
    echo -e "${GREEN}✓ API is healthy and responding${NC}"
else
    echo -e "${YELLOW}⚠ API not responding yet, trying again...${NC}"
    sleep 3
    curl -s http://localhost:8000/health
fi

# Summary
echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}✓ CIAC-Net Shore is ready!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "📍 Services available at:"
echo "  • API:       http://localhost:8000"
echo "  • API Docs:  http://localhost:8000/docs"
echo "  • Database:  localhost:5432"
echo "  • MQTT:      localhost:1883"
echo "  • MinIO:     http://localhost:9000"
echo ""
echo "📚 Next steps:"
echo "  1. Test the API:"
echo "     curl http://localhost:8000/health"
echo ""
echo "  2. Make a prediction:"
echo "     curl -X POST http://localhost:8000/predict \\"
echo "       -H 'Content-Type: application/json' \\"
echo "       -d '{\"lat\": 18.95, \"lon\": 72.83, \"wind_speed\": 15, \"gust\": 22, \"mslp\": 1006, \"wave_hs\": 2.5, \"wave_tp\": 6}'"
echo ""
echo "  3. Run the demo:"
echo "     python demo/simulate_boats.py"
echo ""
echo "  4. View logs:"
echo "     docker-compose logs -f app"
echo ""
echo "  5. Run tests:"
echo "     make test"
echo ""
echo "🛑 To stop services:"
echo "   docker-compose down"
echo ""
