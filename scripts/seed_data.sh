#!/bin/bash
# Seed script for Shopify Neural Merchandising Co-Pilot

echo "Pre-seeding databases with sample data..."

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 15

# Run the seeding script
python3 -m scripts.seed_data

echo "Seeding complete!"
echo "You can now visit http://localhost:3000/dashboard to see the data."
