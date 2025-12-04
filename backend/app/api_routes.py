from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from .models import SessionLocal, GapCluster, ProductBrief
from .clickhouse_client import get_revenue_projection
from .redis_client import get_failed_counts

router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/realtime-gaps")
async def get_realtime_stats(db: Session = Depends(get_db)):
    # Live count from Redis
    failed_count = get_failed_counts()
    
    # Top clusters from Postgres (e.g. top 5 by size)
    top_clusters = db.query(GapCluster).order_by(GapCluster.size.desc()).limit(5).all()
    
    return {
        "failed_search_count": failed_count,
        "top_clusters": top_clusters
    }

@router.get("/gaps", response_model=List[dict])
async def list_gaps(db: Session = Depends(get_db)):
    clusters = db.query(GapCluster).order_by(GapCluster.created_at.desc()).all()
    return [
        {
            "id": c.cluster_id,
            "size": c.size,
            "representative_queries": c.representative_queries,
            "created_at": c.created_at
        }
        for c in clusters
    ]

@router.get("/gap/{cluster_id}")
async def get_gap_detail(cluster_id: str, db: Session = Depends(get_db)):
    cluster = db.query(GapCluster).filter(GapCluster.cluster_id == cluster_id).first()
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")
    
    # Get associated brief if exists
    brief = db.query(ProductBrief).filter(ProductBrief.cluster_id == cluster_id).first()
    
    return {
        "cluster": cluster,
        "brief": brief
    }

@router.get("/revenue-projection/{cluster_id}")
async def get_revenue(cluster_id: str):
    # In a real app, we'd parse the cluster_id to get parameters for the CH query
    revenue = get_revenue_projection(cluster_id)
    return {"cluster_id": cluster_id, "estimated_lost_revenue": revenue}
