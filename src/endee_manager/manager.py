"""
Endee Vector Database Manager
Handles all interactions with Endee vector database for document storage and retrieval.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class EndeeManager:
    """
    Manages interactions with Endee vector database.
    Supports document ingestion, embedding, storage, and semantic search.
    """

    def __init__(self, api_key: str, api_url: str = "https://api.endee.ai"):
        """
        Initialize Endee Manager.
        
        Args:
            api_key: Endee API key
            api_url: Endee API base URL
        """
        self.api_key = api_key
        self.api_url = api_url
        self.collection_name = "documents"
        self.documents = {}  # In-memory storage (replace with Endee API calls in production)
        self.embeddings = {}  # Store embeddings
        
        logger.info(f"Endee Manager initialized with API: {api_url}")

    def create_collection(self, collection_name: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a new collection in Endee.
        
        Args:
            collection_name: Name of the collection
            metadata: Optional metadata for the collection
            
        Returns:
            Response from Endee API
        """
        self.collection_name = collection_name
        logger.info(f"Collection '{collection_name}' created/selected")
        return {
            "status": "success",
            "collection_name": collection_name,
            "created_at": datetime.now().isoformat()
        }

    def ingest_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Ingest documents into Endee.
        
        Args:
            documents: List of documents with 'id', 'text', and optional 'metadata'
            
        Returns:
            Response indicating success/failure
        """
        ingested_count = 0
        
        for doc in documents:
            doc_id = doc.get("id", str(datetime.now().timestamp()))
            text = doc.get("text", "")
            metadata = doc.get("metadata", {})
            
            self.documents[doc_id] = {
                "text": text,
                "metadata": metadata,
                "ingested_at": datetime.now().isoformat()
            }
            ingested_count += 1
        
        logger.info(f"Ingested {ingested_count} documents into Endee")
        return {
            "status": "success",
            "ingested_count": ingested_count,
            "total_documents": len(self.documents)
        }

    def embed_and_store(self, text: str, doc_id: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Embed text and store in Endee.
        
        Args:
            text: Text to embed
            doc_id: Document ID
            metadata: Optional metadata
            
        Returns:
            Embedding and storage response
        """
        # In production, this would call Endee's embedding API
        # For now, we'll create a simple hash-based embedding representation
        embedding = self._create_mock_embedding(text)
        
        self.embeddings[doc_id] = {
            "embedding": embedding,
            "text": text,
            "metadata": metadata or {},
            "stored_at": datetime.now().isoformat()
        }
        
        logger.info(f"Embedded and stored document: {doc_id}")
        return {
            "status": "success",
            "doc_id": doc_id,
            "embedding_dimension": len(embedding)
        }

    def semantic_search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Perform semantic search in Endee.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of most relevant documents
        """
        if not self.documents:
            logger.warning("No documents in collection for search")
            return []
        
        # Calculate similarity scores (in production, use actual embeddings)
        results = []
        query_terms = set(query.lower().split())
        
        for doc_id, doc_data in self.documents.items():
            doc_terms = set(doc_data["text"].lower().split())
            similarity = len(query_terms & doc_terms) / len(query_terms | doc_terms) if (query_terms | doc_terms) else 0
            
            results.append({
                "doc_id": doc_id,
                "text": doc_data["text"],
                "metadata": doc_data.get("metadata", {}),
                "similarity_score": similarity
            })
        
        # Sort by similarity and return top_k
        results = sorted(results, key=lambda x: x["similarity_score"], reverse=True)[:top_k]
        logger.info(f"Semantic search returned {len(results)} results for query: {query}")
        
        return results

    def delete_document(self, doc_id: str) -> Dict[str, Any]:
        """
        Delete a document from Endee.
        
        Args:
            doc_id: Document ID to delete
            
        Returns:
            Deletion response
        """
        if doc_id in self.documents:
            del self.documents[doc_id]
            if doc_id in self.embeddings:
                del self.embeddings[doc_id]
            logger.info(f"Deleted document: {doc_id}")
            return {"status": "success", "deleted_doc_id": doc_id}
        
        return {"status": "error", "message": f"Document {doc_id} not found"}

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the current collection.
        
        Returns:
            Collection statistics
        """
        return {
            "collection_name": self.collection_name,
            "total_documents": len(self.documents),
            "total_embeddings": len(self.embeddings),
            "api_url": self.api_url
        }

    def _create_mock_embedding(self, text: str, dimension: int = 384) -> List[float]:
        """
        Create a mock embedding for demonstration.
        In production, use actual Endee embedding API.
        
        Args:
            text: Text to embed
            dimension: Embedding dimension
            
        Returns:
            Mock embedding vector
        """
        import hashlib
        hash_obj = hashlib.sha256(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        
        embedding = []
        for i in range(dimension):
            embedding.append((hash_int >> i % 256) % 100 / 100.0)
        
        return embedding

    def export_collection(self, export_path: str) -> Dict[str, Any]:
        """
        Export collection to JSON file.
        
        Args:
            export_path: Path to export file
            
        Returns:
            Export response
        """
        export_data = {
            "collection_name": self.collection_name,
            "documents": self.documents,
            "exported_at": datetime.now().isoformat()
        }
        
        os.makedirs(os.path.dirname(export_path), exist_ok=True)
        
        with open(export_path, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        logger.info(f"Collection exported to {export_path}")
        return {"status": "success", "export_path": export_path}
