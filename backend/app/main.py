from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from .embedding import router as embedding_router
from .consumer import router as consumer_router
from .gap_detection import router as gap_router
from .brief_generation import router as brief_router
from .api_routes import router as api_router
from .websocket_manager import manager

app = FastAPI()

# Include routers
app.include_router(embedding_router, prefix="/embedding")
app.include_router(consumer_router, prefix="/consumer")
app.include_router(gap_router, prefix="/gap")
app.include_router(brief_router, prefix="/brief")
app.include_router(api_router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    from .weaviate_client import init_schema
    from .clickhouse_client import init_db as init_ch
    from .models import init_db as init_pg
    
    # Initialize DBs
    init_schema()
    init_ch()
    init_pg()

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, just listen (server broadcasts to all)
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
