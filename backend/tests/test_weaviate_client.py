import pytest
from unittest.mock import MagicMock, patch
from backend.app.weaviate_client import upsert_query_vector, search_similar_vectors

@patch('backend.app.weaviate_client.client')
def test_upsert_query_vector(mock_client):
    # Setup
    query = "test query"
    vector = [0.1, 0.2, 0.3]
    metadata = {"search_id": "123", "timestamp": "2023-01-01", "is_successful": False}
    
    # Execute
    upsert_query_vector(query, vector, metadata)
    
    # Assert
    mock_client.data_object.create.assert_called_once()
    args, kwargs = mock_client.data_object.create.call_args
    assert kwargs['data_object']['query'] == query
    assert kwargs['vector'] == vector

@patch('backend.app.weaviate_client.client')
def test_search_similar_vectors(mock_client):
    # Setup
    mock_client.query.get.return_value.with_near_vector.return_value.with_limit.return_value.do.return_value = {"data": {"Get": {"SearchQuery": [{"query": "result1"}]}}}
    
    # Execute
    results = search_similar_vectors([0.1, 0.2, 0.3])
    
    # Assert
    assert "data" in results
    assert results["data"]["Get"]["SearchQuery"][0]["query"] == "result1"
