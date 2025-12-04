from fastapi import APIRouter
import asyncio
import json
from aiokafka import AIOKafkaConsumer
from .embedding import model
from .weaviate_client import upsert_query_vector
from .clickhouse_client import insert_event
from .redis_client import increment_failed_search
import os

router = APIRouter()

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC = "raw_search_events"

async def consume_events():
    consumer = AIOKafkaConsumer(
        TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        group_id="shopify_copilot_group",
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )
    await consumer.start()
    try:
        async for msg in consumer:
            event = msg.value
            print(f"Processing event: {event['query']}")
            
            # 1. Store in ClickHouse (Batch/Historical)
            insert_event(event)

            # 2. Real-time processing for failed searches
            if not event.get("is_successful"):
                # Increment Redis counter
                increment_failed_search()
                
                # Broadcast to WebSockets
                from .websocket_manager import manager
                await manager.broadcast(json.dumps({"type": "failed_search_increment"}))
                
                # Generate embedding
                vector = model.encode(event["query"]).tolist()
                
                # Store in Weaviate
                upsert_query_vector(event["query"], vector, event)
                
    except Exception as e:
        print(f"Consumer error: {e}")
    finally:
        await consumer.stop()

@router.on_event("startup")
async def startup_event():
    asyncio.create_task(consume_events())
