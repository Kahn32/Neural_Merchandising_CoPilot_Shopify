#!/bin/bash
# Initialization script for databases

echo "Initializing databases..."

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 10

# Initialize Weaviate schema
echo "Initializing Weaviate schema..."
python3 -c "from backend.app.weaviate_client import init_schema; init_schema()"

# Initialize ClickHouse tables
echo "Initializing ClickHouse tables..."
python3 -c "from backend.app.clickhouse_client import init_db; init_db()"

# Initialize PostgreSQL tables
echo "Initializing PostgreSQL tables..."
python3 -c "from backend.app.models import init_db; init_db()"

echo "Database initialization complete!"
