from fastapi import APIRouter
from .redis_client import get_failed_counts

router = APIRouter()

@router.get("/realtime-gaps")
async def get_realtime_gaps():
    count = get_failed_counts()
    # Placeholder for top clusters (would come from Postgres)
    top_clusters = []
    return {
        "failed_search_count": count,
        "top_clusters": top_clusters
    }
