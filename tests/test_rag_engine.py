"""
Tests for RAG Engine
"""

import pytest
from src.endee_manager.manager import EndeeManager
from src.rag_engine.rag import RAGEngine


@pytest.fixture
def rag_engine():
    """Fixture for RAG Engine"""
    endee_manager = EndeeManager(api_key="test-key")
    
    # Ingest sample documents
    documents = [
        {
            "id": "doc1",
            "text": "Machine learning is a method of data analysis that automates analytical model building.",
            "metadata": {"category": "AI"}
        },
        {
            "id": "doc2",
            "text": "Deep learning is part of a broader family of machine learning methods.",
            "metadata": {"category": "AI"}
        }
    ]
    endee_manager.ingest_documents(documents)
    
    return RAGEngine(endee_manager)


def test_process_query(rag_engine):
    """Test query processing"""
    result = rag_engine.process_query(
        query="What is machine learning?",
        top_k=5,
        include_sources=True
    )
    
    assert "answer" in result
    assert result["query"] == "What is machine learning?"
    assert "sources" in result


def test_conversation_history(rag_engine):
    """Test conversation history"""
    rag_engine.process_query("First question?")
    rag_engine.process_query("Second question?")
    
    history = rag_engine.get_conversation_history()
    assert len(history) == 2


def test_clear_conversation_history(rag_engine):
    """Test clearing conversation history"""
    rag_engine.process_query("Test question?")
    rag_engine.clear_conversation_history()
    
    history = rag_engine.get_conversation_history()
    assert len(history) == 0
