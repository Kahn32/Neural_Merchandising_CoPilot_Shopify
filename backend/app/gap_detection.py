from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import asyncio
from sklearn.cluster import DBSCAN
import numpy as np
from .weaviate_client import client as weaviate_client, CLASS_NAME
from .models import SessionLocal, GapCluster
import json
from datetime import datetime, timedelta

router = APIRouter()

class GapRequest(BaseModel):
    queries: List[str]

class GapResponse(BaseModel):
    clusters: List[dict]

async def run_clustering_job():
    print("Running gap detection job...")
    try:
        # 1. Fetch failed searches from last 7 days (mocked query for simplicity)
        # In production: use Weaviate filters for timestamp
        result = (
            weaviate_client.query
            .get(CLASS_NAME, ["query", "is_successful"])
            .with_additional(["vector"])
            .with_limit(1000)
            .do()
        )
        
        objects = result.get("data", {}).get("Get", {}).get(CLASS_NAME, [])
        failed_objects = [obj for obj in objects if obj.get("is_successful") is False]
        
        if not failed_objects:
            print("No failed searches to cluster.")
            return

        vectors = [obj["_additional"]["vector"] for obj in failed_objects]
        queries = [obj["query"] for obj in failed_objects]
        
        if len(vectors) < 10:
            print("Not enough data points for clustering.")
            return

        # 2. DBSCAN Clustering
        # eps=0.5 (distance threshold), min_samples=5
        clustering = DBSCAN(eps=0.5, min_samples=5, metric="cosine").fit(vectors)
        labels = clustering.labels_
        
        # 3. Process Clusters
        unique_labels = set(labels)
        db = SessionLocal()
        
        for label in unique_labels:
            if label == -1:
                continue # Noise
            
            cluster_indices = [i for i, l in enumerate(labels) if l == label]
            cluster_queries = [queries[i] for i in cluster_indices]
            
            # Simple representative: most frequent or just first few
            representative = list(set(cluster_queries))[:10]
            
            # Persist to Postgres
            cluster_id = f"gap_{label}_{datetime.utcnow().strftime('%Y%m%d%H')}"
            
            existing = db.query(GapCluster).filter(GapCluster.cluster_id == cluster_id).first()
            if not existing:
                new_cluster = GapCluster(
                    cluster_id=cluster_id,
                    representative_queries=representative,
                    size=len(cluster_indices),
                    avg_distance=0.0 # Placeholder
                )
                db.add(new_cluster)
                print(f"Detected gap cluster: {cluster_id} (Size: {len(cluster_indices)})")
        
        db.commit()
        db.close()
        
    except Exception as e:
        print(f"Gap detection error: {e}")

@router.post("/detect_gaps", response_model=GapResponse)
async def detect_gaps(request: GapRequest):
    # Manual trigger
    await run_clustering_job()
    return GapResponse(clusters=[{"status": "job_triggered"}])

@router.on_event("startup")
async def startup_event():
    # Run periodically (e.g., every hour)
    # For demo, we just run it once after a delay or loop
    async def loop():
        while True:
            await asyncio.sleep(60) # Run every minute for demo
            await run_clustering_job()
    asyncio.create_task(loop())
