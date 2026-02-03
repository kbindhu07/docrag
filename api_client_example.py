#!/usr/bin/env python
"""
API Client Example
Demonstrates how to interact with the DocRAG API
"""

import requests
import json
import time
from typing import Dict, List, Any


class DocRAGClient:
    """Client for interacting with DocRAG API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        response = self.session.get(f"{self.base_url}/health")
        return response.json()
    
    def ingest_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Ingest documents into the system"""
        payload = {"documents": documents}
        response = self.session.post(
            f"{self.base_url}/documents/ingest",
            json=payload
        )
        return response.json()
    
    def query(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """Execute a RAG query"""
        payload = {"query": query, "top_k": top_k}
        response = self.session.post(
            f"{self.base_url}/query",
            json=payload
        )
        return response.json()
    
    def search_documents(self, q: str, top_k: int = 5) -> Dict[str, Any]:
        """Search documents"""
        params = {"q": q, "top_k": top_k}
        response = self.session.get(
            f"{self.base_url}/documents/search",
            params=params
        )
        return response.json()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        response = self.session.get(f"{self.base_url}/stats")
        return response.json()
    
    def get_history(self) -> Dict[str, Any]:
        """Get conversation history"""
        response = self.session.get(f"{self.base_url}/history")
        return response.json()
    
    def delete_document(self, doc_id: str) -> Dict[str, Any]:
        """Delete a document"""
        response = self.session.delete(f"{self.base_url}/documents/{doc_id}")
        return response.json()


def main():
    """Example usage of DocRAG client"""
    client = DocRAGClient()
    
    print("DocRAG API Client Example")
    print("=" * 60)
    
    # Check health
    print("\n[1] Checking API health...")
    try:
        health = client.health_check()
        print(f"✓ API is healthy: {health}")
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to API. Make sure it's running on http://localhost:8000")
        return
    
    # Ingest documents
    print("\n[2] Ingesting documents...")
    documents = [
        {
            "id": "doc1",
            "text": "Endee is a powerful vector database for AI applications.",
            "metadata": {"source": "docs"}
        },
        {
            "id": "doc2",
            "text": "Vector databases enable semantic search and similarity matching.",
            "metadata": {"source": "docs"}
        }
    ]
    
    ingest_result = client.ingest_documents(documents)
    print(f"✓ Ingestion result: {ingest_result}")
    
    # Wait a moment for documents to be indexed
    time.sleep(1)
    
    # Get statistics
    print("\n[3] Getting collection statistics...")
    stats = client.get_stats()
    print(f"✓ Collection stats: {json.dumps(stats, indent=2)}")
    
    # Search documents
    print("\n[4] Searching documents...")
    search_result = client.search_documents("vector database", top_k=5)
    print(f"✓ Search results: {json.dumps(search_result, indent=2)}")
    
    # Process query (RAG)
    print("\n[5] Processing RAG query...")
    query_result = client.query("What is a vector database?", top_k=5)
    print(f"✓ Query result: {json.dumps(query_result, indent=2)}")
    
    # Get conversation history
    print("\n[6] Getting conversation history...")
    history = client.get_history()
    print(f"✓ History: {json.dumps(history, indent=2)}")
    
    print("\n" + "=" * 60)
    print("Example completed!")


if __name__ == "__main__":
    main()
