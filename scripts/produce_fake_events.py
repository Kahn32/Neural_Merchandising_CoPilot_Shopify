import json
import time
import uuid
import random
from datetime import datetime
from kafka import KafkaProducer

# Configuration
KAFKA_BROKER = 'localhost:9092'
TOPIC = 'raw_search_events'

# Sample data
QUERIES = [
    "vegan leather laptop bag",
    "sustainable activewear",
    "red running shoes",
    "wireless headphones noise cancelling",
    "organic cotton t-shirt",
    "blue jeans size 32",
    "summer dress floral",
    "mens winter jacket waterproof",
    "yoga mat non slip",
    "ceramic coffee mug"
]

def generate_event():
    is_successful = random.choice([True, False])
    query = random.choice(QUERIES)
    
    # Simulate a gap: "sustainable activewear" is often unsuccessful
    if query == "sustainable activewear":
        is_successful = random.choice([True, False, False, False]) # 75% fail

    return {
        "search_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "user_id": f"UID_{random.randint(100, 999)}",
        "query": query,
        "is_successful": is_successful,
        "device": random.choice(["mobile", "desktop", "tablet"])
    }

def main():
    print(f"Connecting to Kafka at {KAFKA_BROKER}...")
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        print("Connected. Generating events...")
        
        while True:
            event = generate_event()
            producer.send(TOPIC, event)
            print(f"Sent: {event['query']} (Success: {event['is_successful']})")
            time.sleep(random.uniform(0.5, 2.0))
            
    except Exception as e:
        print(f"Error: {e}")
        print("Ensure Docker stack is running: docker compose up -d")

if __name__ == "__main__":
    main()
