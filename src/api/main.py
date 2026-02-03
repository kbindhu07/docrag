"""
FastAPI Application
Main API server for DocRAG application.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

# Import application modules
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from endee_manager.manager import EndeeManager
from rag_engine.rag import RAGEngine
from rag_engine.recommendations import RecommendationsEngine
from rag_engine.agent import Agent

# Initialize FastAPI app
app = FastAPI(
    title=os.getenv("APP_NAME", "DocRAG"),
    version=os.getenv("APP_VERSION", "1.0.0"),
    description="RAG System using Endee Vector Database"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize managers
endee_api_key = os.getenv("ENDEE_API_KEY", "demo-key")
endee_api_url = os.getenv("ENDEE_API_URL", "https://api.endee.ai")

endee_manager = EndeeManager(api_key=endee_api_key, api_url=endee_api_url)
rag_engine = RAGEngine(endee_manager=endee_manager)
recommendations_engine = RecommendationsEngine(endee_manager=endee_manager)
agent = Agent(endee_manager=endee_manager, rag_engine=rag_engine)


# Pydantic models
class Document(BaseModel):
    """Document model"""
    id: str = Field(..., description="Unique document ID")
    text: str = Field(..., description="Document text content")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Optional metadata")


class DocumentList(BaseModel):
    """List of documents"""
    documents: List[Document]


class Query(BaseModel):
    """Query model"""
    query: str = Field(..., description="Search query")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of top results")


class QueryResponse(BaseModel):
    """Query response model"""
    query: str
    answer: str
    retrieved_documents_count: int
    sources: Optional[List[Dict[str, Any]]] = None
    timestamp: str


class CollectionStats(BaseModel):
    """Collection statistics"""
    collection_name: str
    total_documents: int
    total_embeddings: int
    api_url: str


# Routes

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "message": "DocRAG - RAG System with Endee Vector Database",
        "version": os.getenv("APP_VERSION", "1.0.0"),
        "status": "operational"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "endee_connected": True,
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }


@app.post("/documents/ingest", tags=["Documents"])
async def ingest_documents(doc_list: DocumentList):
    """
    Ingest documents into the vector database.
    
    Args:
        doc_list: List of documents to ingest
        
    Returns:
        Ingestion result
    """
    try:
        documents = [doc.dict() for doc in doc_list.documents]
        result = endee_manager.ingest_documents(documents)
        
        # Embed and store each document
        for doc in documents:
            endee_manager.embed_and_store(
                text=doc["text"],
                doc_id=doc["id"],
                metadata=doc.get("metadata")
            )
        
        return {
            "status": "success",
            "message": f"Ingested {result['ingested_count']} documents",
            "details": result
        }
    
    except Exception as e:
        logger.error(f"Error ingesting documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query", tags=["RAG"])
async def process_query(query: Query) -> QueryResponse:
    """
    Process a query using RAG.
    
    Args:
        query: Query object with search query and parameters
        
    Returns:
        Query response with answer and sources
    """
    try:
        result = rag_engine.process_query(
            query=query.query,
            top_k=query.top_k,
            include_sources=True
        )
        
        return QueryResponse(**result)
    
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query/conversation", tags=["RAG"])
async def conversation_query(query: Query) -> QueryResponse:
    """
    Process a multi-turn conversation query.
    
    Args:
        query: Query object
        
    Returns:
        Query response with conversation context
    """
    try:
        result = rag_engine.multi_turn_conversation(
            query=query.query,
            top_k=query.top_k
        )
        
        return QueryResponse(**result)
    
    except Exception as e:
        logger.error(f"Error processing conversation query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents/search", tags=["Documents"])
async def search_documents(q: str, top_k: int = 5):
    """
    Search documents using semantic search.
    
    Args:
        q: Search query
        top_k: Number of top results
        
    Returns:
        Search results
    """
    try:
        results = endee_manager.semantic_search(q, top_k=top_k)
        return {
            "query": q,
            "results_count": len(results),
            "results": results
        }
    
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/documents/{doc_id}", tags=["Documents"])
async def delete_document(doc_id: str):
    """
    Delete a document from the collection.
    
    Args:
        doc_id: Document ID
        
    Returns:
        Deletion result
    """
    try:
        result = endee_manager.delete_document(doc_id)
        
        if result["status"] == "error":
            raise HTTPException(status_code=404, detail=result["message"])
        
        return result
    
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats", tags=["Statistics"])
async def get_stats() -> CollectionStats:
    """
    Get collection statistics.
    
    Returns:
        Collection statistics
    """
    try:
        stats = endee_manager.get_collection_stats()
        return CollectionStats(**stats)
    
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history", tags=["RAG"])
async def get_conversation_history():
    """
    Get conversation history.
    
    Returns:
        Conversation history
    """
    try:
        history = rag_engine.get_conversation_history()
        return {
            "count": len(history),
            "history": history
        }
    
    except Exception as e:
        logger.error(f"Error retrieving history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/history", tags=["RAG"])
async def clear_history():
    """
    Clear conversation history.
    
    Returns:
        Success message
    """
    try:
        rag_engine.clear_conversation_history()
        return {"status": "success", "message": "Conversation history cleared"}
    
    except Exception as e:
        logger.error(f"Error clearing history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== RECOMMENDATIONS ENDPOINTS ====================

@app.post("/recommendations/track-interaction", tags=["Recommendations"])
async def track_interaction(user_id: str, doc_id: str, interaction_type: str = "view", score: float = 1.0):
    """
    Track user interaction with a document.
    
    Args:
        user_id: User identifier
        doc_id: Document ID
        interaction_type: Type of interaction (view, like, search, share)
        score: Relevance score (0-1)
        
    Returns:
        Success message
    """
    try:
        recommendations_engine.track_interaction(user_id, doc_id, interaction_type, score)
        return {"status": "success", "message": "Interaction tracked"}
    
    except Exception as e:
        logger.error(f"Error tracking interaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/recommendations/similar/{doc_id}", tags=["Recommendations"])
async def get_similar_documents(doc_id: str, top_k: int = 5):
    """
    Get documents similar to a given document.
    
    Args:
        doc_id: Reference document ID
        top_k: Number of recommendations
        
    Returns:
        Similar documents
    """
    try:
        results = recommendations_engine.get_similar_documents(doc_id, top_k=top_k)
        return {
            "reference_doc_id": doc_id,
            "results_count": len(results),
            "recommendations": results
        }
    
    except Exception as e:
        logger.error(f"Error getting similar documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/recommendations/personalized/{user_id}", tags=["Recommendations"])
async def get_personalized_recommendations(user_id: str, top_k: int = 5):
    """
    Get personalized recommendations for a user.
    
    Args:
        user_id: User identifier
        top_k: Number of recommendations
        
    Returns:
        Personalized recommendations
    """
    try:
        results = recommendations_engine.get_personalized_recommendations(user_id, top_k=top_k)
        return {
            "user_id": user_id,
            "results_count": len(results),
            "recommendations": results
        }
    
    except Exception as e:
        logger.error(f"Error getting personalized recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/recommendations/trending", tags=["Recommendations"])
async def get_trending_documents(top_k: int = 5):
    """
    Get trending documents based on interaction frequency.
    
    Args:
        top_k: Number of trending documents
        
    Returns:
        Trending documents
    """
    try:
        results = recommendations_engine.get_trending_documents(top_k=top_k)
        return {
            "results_count": len(results),
            "trending_documents": results
        }
    
    except Exception as e:
        logger.error(f"Error getting trending documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/recommendations/user-context/{user_id}", tags=["Recommendations"])
async def get_recommendation_context(user_id: str):
    """
    Get comprehensive recommendation context for a user.
    
    Args:
        user_id: User identifier
        
    Returns:
        Recommendation context
    """
    try:
        context = recommendations_engine.get_recommendation_context(user_id)
        return context
    
    except Exception as e:
        logger.error(f"Error getting recommendation context: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== AGENT ENDPOINTS ====================

@app.post("/agent/execute-workflow", tags=["Agent"])
async def execute_workflow(query: Query):
    """
    Execute a multi-step agent workflow.
    
    Args:
        query: User query
        
    Returns:
        Workflow execution result
    """
    try:
        result = agent.execute_workflow(query.query, max_steps=5)
        return result
    
    except Exception as e:
        logger.error(f"Error executing workflow: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/agent/workflow-history", tags=["Agent"])
async def get_workflow_history():
    """
    Get workflow execution history.
    
    Returns:
        Workflow history
    """
    try:
        history = agent.get_workflow_history()
        return {
            "count": len(history),
            "workflows": history
        }
    
    except Exception as e:
        logger.error(f"Error getting workflow history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/agent/action-log", tags=["Agent"])
async def get_action_log():
    """
    Get agent action log.
    
    Returns:
        Action log
    """
    try:
        log = agent.get_action_log()
        return {
            "count": len(log),
            "actions": log
        }
    
    except Exception as e:
        logger.error(f"Error getting action log: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/agent/clear-history", tags=["Agent"])
async def clear_agent_history():
    """
    Clear agent workflow and action history.
    
    Returns:
        Success message
    """
    try:
        agent.clear_history()
        return {"status": "success", "message": "Agent history cleared"}
    
    except Exception as e:
        logger.error(f"Error clearing agent history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/docs-ui", include_in_schema=False)
async def get_docs():
    """Redirect to Swagger UI"""
    return {"docs_url": "/docs"}


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=os.getenv("DEBUG", "False").lower() == "true"
    )
