import pytest
from unittest.mock import MagicMock, patch
from backend.app.redis_client import increment_failed_search, get_failed_counts

@patch('backend.app.redis_client.redis_client')
def test_increment_failed_search(mock_redis):
    # Setup
    mock_redis.incr.return_value = 1
    
    # Execute
    increment_failed_search()
    
    # Assert
    mock_redis.incr.assert_called_once_with("failed_search_count")

@patch('backend.app.redis_client.redis_client')
def test_get_failed_counts(mock_redis):
    # Setup
    mock_redis.get.return_value = b"10"
    
    # Execute
    count = get_failed_counts()
    
    # Assert
    mock_redis.get.assert_called_once_with("failed_search_count")
    assert count == 10

@patch('backend.app.redis_client.redis_client')
def test_get_failed_counts_none(mock_redis):
    # Setup
    mock_redis.get.return_value = None
    
    # Execute
    count = get_failed_counts()
    
    # Assert
    assert count == 0
