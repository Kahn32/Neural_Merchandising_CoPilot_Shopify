from clickhouse_driver import Client
import os
import json

CLICKHOUSE_HOST = os.getenv("CLICKHOUSE_HOST", "localhost")
CLICKHOUSE_PORT = int(os.getenv("CLICKHOUSE_PORT", 9000))

client = Client(host=CLICKHOUSE_HOST, port=CLICKHOUSE_PORT)

def init_db():
    """Initializes the ClickHouse table."""
    try:
        # Create table for search events
        # Using MergeTree for efficient analytics
        ddl = """
        CREATE TABLE IF NOT EXISTS search_events (
            search_id String,
            timestamp DateTime,
            user_id String,
            query String,
            is_successful UInt8,
            device String
        ) ENGINE = MergeTree()
        ORDER BY (timestamp, is_successful)
        """
        client.execute(ddl)
        print("ClickHouse table 'search_events' initialized.")
    except Exception as e:
        print(f"Error initializing ClickHouse: {e}")

def insert_event(event):
    """Inserts a single event into ClickHouse."""
    try:
        # ClickHouse driver expects a list of dictionaries or tuples
        # We need to convert boolean to 0/1 for UInt8
        event_row = {
            'search_id': event['search_id'],
            'timestamp': event['timestamp'].replace('Z', ''), # Simple ISO fix
            'user_id': event['user_id'],
            'query': event['query'],
            'is_successful': 1 if event['is_successful'] else 0,
            'device': event['device']
        }
        client.execute('INSERT INTO search_events VALUES', [event_row])
    except Exception as e:
        print(f"Error inserting into ClickHouse: {e}")

def get_revenue_projection(cluster_id):
    """
    Placeholder for complex analytical query.
    In reality, this would join with product data or use historical conversion rates.
    """
    # Dummy logic: Count failed searches for similar queries (mocked)
    return 15000.00 # Mock value
