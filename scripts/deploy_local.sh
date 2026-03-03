#!/bin/bash
# Local deployment script for Shopify Neural Merchandising Co-Pilot

echo "🚀 Starting Shopify Neural Merchandising Co-Pilot..."

# 1. Start all infrastructure services
echo "Step 1: Starting Docker Compose services..."
docker-compose up -d

# 2. Wait for services to be healthy
echo "Step 2: Waiting for databases to initialize (30 seconds)..."
sleep 30

# 3. Initialize schemas
echo "Step 3: Initializing database schemas..."
docker-compose exec app-backend python3 -m scripts.init_dbs

# 4. Seed with initial data
echo "Step 4: Seeding sample data..."
docker-compose exec app-backend python3 -m scripts.seed_data

# 5. Build and start frontend
echo "Step 5: Starting frontend dashboard..."
cd frontend && npm run dev &

# 6. Start events producer in background
echo "Step 6: Starting live search events producer..."
python3 scripts/produce_fake_events.py &

echo "✅ Stack is up and running!"
echo "Dashboard: http://localhost:3000/dashboard"
echo "Backend API: http://localhost:8000/health"
