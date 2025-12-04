import weaviate
import os
import json

WEAVIATE_HOST = os.getenv("WEAVIATE_HOST", "localhost")
WEAVIATE_PORT = int(os.getenv("WEAVIATE_PORT", 8080))

# Initialize Weaviate client
client = weaviate.Client(
    url=f"http://{WEAVIATE_HOST}:{WEAVIATE_PORT}",
)

CLASS_NAME = "SearchQuery"

def init_schema():
    """Initializes the Weaviate schema if it doesn't exist."""
    if not client.schema.exists(CLASS_NAME):
        schema = {
            "class": CLASS_NAME,
            "vectorizer": "none", # We provide our own vectors
            "properties": [
                {
                    "name": "query",
                    "dataType": ["text"],
                },
                {
                    "name": "timestamp",
                    "dataType": ["date"],
                },
                {
                    "name": "search_id",
                    "dataType": ["string"],
                },
                 {
                    "name": "is_successful",
                    "dataType": ["boolean"],
                }
            ]
        }
        client.schema.create_class(schema)
        print(f"Schema for {CLASS_NAME} created.")
    else:
        print(f"Schema for {CLASS_NAME} already exists.")

def upsert_query_vector(query_text, vector, metadata):
    """
    Stores a query vector with metadata.
    metadata should include: search_id, timestamp, is_successful
    """
    try:
        client.data_object.create(
            data_object={
                "query": query_text,
                "timestamp": metadata.get("timestamp"),
                "search_id": metadata.get("search_id"),
                "is_successful": metadata.get("is_successful")
            },
            class_name=CLASS_NAME,
            vector=vector
        )
    except Exception as e:
        print(f"Error inserting into Weaviate: {e}")

def search_similar_vectors(vector, limit=10):
    """Searches for similar vectors."""
    try:
        result = (
            client.query
            .get(CLASS_NAME, ["query", "search_id"])
            .with_near_vector({"vector": vector})
            .with_limit(limit)
            .do()
        )
        return result
    except Exception as e:
        print(f"Error searching Weaviate: {e}")
        return []
