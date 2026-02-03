"""
Tests for Endee Manager
"""

import pytest
from src.endee_manager.manager import EndeeManager


@pytest.fixture
def endee_manager():
    """Fixture for EndeeManager"""
    return EndeeManager(api_key="test-key")


def test_create_collection(endee_manager):
    """Test collection creation"""
    result = endee_manager.create_collection("test_collection")
    assert result["status"] == "success"
    assert result["collection_name"] == "test_collection"


def test_ingest_documents(endee_manager):
    """Test document ingestion"""
    documents = [
        {
            "id": "doc1",
            "text": "This is a test document about machine learning.",
            "metadata": {"source": "test"}
        },
        {
            "id": "doc2",
            "text": "This document discusses artificial intelligence and neural networks.",
            "metadata": {"source": "test"}
        }
    ]
    
    result = endee_manager.ingest_documents(documents)
    assert result["status"] == "success"
    assert result["ingested_count"] == 2


def test_semantic_search(endee_manager):
    """Test semantic search"""
    # First ingest documents
    documents = [
        {
            "id": "doc1",
            "text": "Machine learning is a subset of artificial intelligence",
            "metadata": {"category": "AI"}
        }
    ]
    endee_manager.ingest_documents(documents)
    
    # Search
    results = endee_manager.semantic_search("machine learning AI", top_k=5)
    assert len(results) > 0
    assert results[0]["doc_id"] == "doc1"


def test_delete_document(endee_manager):
    """Test document deletion"""
    # Ingest a document
    endee_manager.ingest_documents([
        {"id": "test_doc", "text": "Test document"}
    ])
    
    # Delete it
    result = endee_manager.delete_document("test_doc")
    assert result["status"] == "success"
    
    # Try to search - should not find it
    results = endee_manager.semantic_search("test", top_k=5)
    assert len(results) == 0


def test_get_collection_stats(endee_manager):
    """Test getting collection statistics"""
    endee_manager.ingest_documents([
        {"id": "doc1", "text": "Test document"}
    ])
    
    stats = endee_manager.get_collection_stats()
    assert "collection_name" in stats
    assert stats["total_documents"] == 1
