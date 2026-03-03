import json
import datetime
import uuid
from backend.app.weaviate_client import upsert_query_vector
from backend.app.models import SessionLocal, GapCluster, ProductBrief
from backend.app.embedding import model
from backend.app.clickhouse_client import insert_event

def seed_weaviate():
    print("Seeding Weaviate with failed search examples...")
    failed_searches = [
        "sustainable hemp activewear for men",
        "organic cotton bike shorts with pockets",
        "recycled polyester yoga mat extra thick",
        "biodegradable running shoes for marathon",
        "plant-based compression socks high pressure",
        "eco-friendly tennis skirt with ball pocket",
        "natural rubber resistance bands pro set",
        "fair trade certified hiking boots waterproof",
        "tencel fabric gym towels pack of 5",
        "cork yoga block set of 2 non-slip"
    ]
    
    # Simulate a cluster of similar searches
    for i in range(25):
        query = "sustainable hemp activewear for men"
        vector = model.encode(query).tolist()
        metadata = {
            "search_id": str(uuid.uuid4()),
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "is_successful": False
        }
        upsert_query_vector(query, vector, metadata)
        
        # Also seed ClickHouse for these events
        insert_event({
            "search_id": metadata["search_id"],
            "timestamp": metadata["timestamp"],
            "user_id": "user_123",
            "query": query,
            "is_successful": False,
            "device": "mobile"
        })

    print("Weaviate seeding complete.")

def seed_postgres():
    print("Seeding PostgreSQL with representative clusters and briefs...")
    db = SessionLocal()
    
    cluster_id = "gap_hemp_activewear_seed"
    existing = db.query(GapCluster).filter(GapCluster.cluster_id == cluster_id).first()
    
    if not existing:
        new_cluster = GapCluster(
            cluster_id=cluster_id,
            representative_queries=["sustainable hemp leggings", "men's hemp gym shorts", "breathable hemp activewear"],
            size=75,
            avg_distance=0.15
        )
        db.add(new_cluster)
        
        new_brief = ProductBrief(
            cluster_id=cluster_id,
            product_name="EcoPulse Hemp Performance Line",
            description="The first high-performance activewear crafted from a proprietary hemp-tencel blend. Designed for the eco-conscious athlete who demands durability and breathability.",
            key_features=["Anti-bacterial hemp fiber", "4-way stretch tencel", "Zero-waste manufacturing", "Moisture-wicking"],
            suggested_price="$85.00",
            estimated_lost_revenue=15400.50,
            status="generated"
        )
        db.add(new_brief)
        db.commit()
    
    db.close()
    print("PostgreSQL seeding complete.")

if __name__ == "__main__":
    seed_weaviate()
    seed_postgres()
