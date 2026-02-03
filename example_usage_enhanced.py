"""
Enhanced Example Usage - DocRAG with Recommendations and Agent Workflows
Demonstrates RAG, Semantic Search, Recommendations, and Agentic AI workflows.
"""

import sys
import os
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from endee_manager.manager import EndeeManager
from rag_engine.rag import RAGEngine
from rag_engine.recommendations import RecommendationsEngine
from rag_engine.agent import Agent


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def load_sample_documents():
    """Load sample documents for demonstration."""
    return [
        {
            "id": "doc1",
            "text": "Artificial Intelligence (AI) is the simulation of human intelligence by machines, especially computer systems. These systems are designed to perform tasks that typically require human intelligence.",
            "metadata": {"source": "wiki", "category": "AI", "year": 2024}
        },
        {
            "id": "doc2",
            "text": "Machine Learning is a subset of artificial intelligence that focuses on the development of algorithms and statistical models that enable computers to improve their performance on a specific task through experience.",
            "metadata": {"source": "wiki", "category": "AI", "year": 2024}
        },
        {
            "id": "doc3",
            "text": "Deep Learning is a technique used in machine learning that teaches computers to learn from experience and understand the world in terms of a hierarchy of concepts. It uses artificial neural networks.",
            "metadata": {"source": "wiki", "category": "AI", "year": 2024}
        },
        {
            "id": "doc4",
            "text": "Natural Language Processing (NLP) is a branch of artificial intelligence that helps computers understand, interpret, and generate human language. NLP enables machines to communicate with humans naturally.",
            "metadata": {"source": "wiki", "category": "AI", "year": 2024}
        },
        {
            "id": "doc5",
            "text": "Computer Vision is an interdisciplinary scientific field that deals with how digital images and videos are processed by computers to gain high-level understanding. It's a key AI application.",
            "metadata": {"source": "wiki", "category": "AI", "year": 2024}
        }
    ]


def main():
    """Main example execution."""
    
    print_section("DocRAG - Enhanced with Recommendations & Agent Workflows")
    
    # [1] Initialize Endee Manager
    print("\n[1] Initializing Endee Manager...")
    endee_manager = EndeeManager(api_key="demo-key")
    print("✓ Endee Manager initialized")
    
    # [2] Create collection
    print("\n[2] Creating collection...")
    endee_manager.create_collection("ai_knowledge_base")
    print("✓ Collection created: ai_knowledge_base")
    
    # [3] Load and ingest documents
    print("\n[3] Loading and ingesting sample documents...")
    documents = load_sample_documents()
    result = endee_manager.ingest_documents(documents)
    print(f"✓ Ingested {result['ingested_count']} documents")
    print(f"  Total documents in collection: {result['total_documents']}")
    
    # [4] Embed documents
    print("\n[4] Embedding documents...")
    for doc in documents:
        endee_manager.embed_and_store(
            text=doc["text"],
            doc_id=doc["id"],
            metadata=doc.get("metadata")
        )
    print(f"✓ Embedded {len(documents)} documents")
    
    # [5] Initialize RAG Engine
    print("\n[5] Initializing RAG Engine...")
    rag_engine = RAGEngine(endee_manager=endee_manager)
    print("✓ RAG Engine initialized")
    
    # [6] Initialize Recommendations Engine
    print("\n[6] Initializing Recommendations Engine...")
    recommendations_engine = RecommendationsEngine(endee_manager=endee_manager)
    print("✓ Recommendations Engine initialized")
    
    # [7] Initialize Agent
    print("\n[7] Initializing Agent...")
    agent = Agent(endee_manager=endee_manager, rag_engine=rag_engine)
    print("✓ Agent initialized")
    
    # ==================== RAG & SEMANTIC SEARCH DEMO ====================
    print_section("RAG & Semantic Search Examples")
    
    queries = [
        "What is artificial intelligence?",
        "Explain the difference between machine learning and deep learning",
        "What are applications of natural language processing?"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\nQuery {i}: {query}")
        print("-" * 60)
        
        result = rag_engine.process_query(query, top_k=3)
        print(f"Answer: {result['answer'][:200]}...")
        print(f"Retrieved documents: {result['retrieved_documents_count']}")
        
        if result.get("sources"):
            print("Sources:")
            for source in result["sources"][:2]:
                print(f"  - Doc ID: {source['doc_id']}, Similarity: {source['similarity_score']:.2f}")
    
    # ==================== RECOMMENDATIONS DEMO ====================
    print_section("Recommendations Engine Examples")
    
    # Track user interactions
    print("\n[1] Tracking user interactions...")
    recommendations_engine.track_interaction("user1", "doc1", "view", 0.95)
    recommendations_engine.track_interaction("user1", "doc2", "like", 0.9)
    recommendations_engine.track_interaction("user1", "doc3", "view", 0.85)
    recommendations_engine.track_interaction("user2", "doc1", "view", 0.8)
    recommendations_engine.track_interaction("user2", "doc4", "like", 0.92)
    print("✓ Tracked 5 user interactions")
    
    # Get similar documents
    print("\n[2] Getting documents similar to doc1...")
    similar = recommendations_engine.get_similar_documents("doc1", top_k=3)
    print(f"✓ Found {len(similar)} similar documents")
    for doc in similar:
        print(f"  - {doc['doc_id']}: Similarity {doc['similarity_score']:.2f}")
    
    # Get personalized recommendations
    print("\n[3] Getting personalized recommendations for user1...")
    personal = recommendations_engine.get_personalized_recommendations("user1", top_k=3)
    print(f"✓ Found {len(personal)} personalized recommendations")
    for doc in personal:
        print(f"  - {doc['doc_id']}: Similarity {doc['similarity_score']:.2f}")
    
    # Get trending documents
    print("\n[4] Getting trending documents...")
    trending = recommendations_engine.get_trending_documents(top_k=3)
    print(f"✓ Found {len(trending)} trending documents")
    for doc in trending:
        print(f"  - {doc['doc_id']}: {doc['interaction_count']} interactions")
    
    # Get user context
    print("\n[5] Getting recommendation context for user1...")
    context = recommendations_engine.get_recommendation_context("user1")
    print(f"✓ User has {context['interaction_count']} interactions")
    print(f"  Personalized recommendations: {len(context['personalized'])}")
    print(f"  Trending documents: {len(context['trending'])}")
    
    # ==================== AGENTIC AI WORKFLOWS DEMO ====================
    print_section("Agentic AI Workflows Examples")
    
    agent_queries = [
        "Explain how machine learning differs from deep learning and list applications",
        "What is the relationship between AI, machine learning, and natural language processing?",
        "Compare computer vision and natural language processing"
    ]
    
    for i, query in enumerate(agent_queries, 1):
        print(f"\n[Workflow {i}] Query: {query}")
        print("-" * 60)
        
        workflow_result = agent.execute_workflow(query, max_steps=5)
        
        print(f"Status: ✓ Completed")
        print(f"Steps Executed: {workflow_result['steps_executed']}")
        print(f"Plan Summary:")
        for step in workflow_result['plan']['steps'][:3]:
            print(f"  - Step {step['step_number']}: {step['action']} - {step['description']}")
        
        print(f"\nFinal Answer Preview:")
        print(workflow_result['final_answer'][:300] + "...")
    
    # ==================== STATISTICS & SUMMARY ====================
    print_section("Collection Statistics & Summary")
    
    stats = endee_manager.get_collection_stats()
    print(f"Collection Name: {stats['collection_name']}")
    print(f"Total Documents: {stats['total_documents']}")
    print(f"Total Embeddings: {stats['total_embeddings']}")
    
    print("\nConversation History:")
    history = rag_engine.get_conversation_history()
    print(f"Total interactions: {len(history)}")
    
    print("\nAgent Execution Summary:")
    workflows = agent.get_workflow_history()
    print(f"Total workflows executed: {len(workflows)}")
    
    print("\nUser Interaction Summary:")
    interactions_user1 = recommendations_engine.get_user_interaction_history("user1")
    print(f"User1 interactions: {len(interactions_user1)}")
    
    # ==================== EXPORT ====================
    print("\n[9] Exporting collection...")
    endee_manager.export_collection("data/exported_collection.json")
    print("✓ Collection exported to data/exported_collection.json")
    
    print_section("Enhanced Demo Completed Successfully!")
    print("\nFeatures Demonstrated:")
    print("  ✓ Semantic Search with Endee")
    print("  ✓ RAG (Retrieval Augmented Generation)")
    print("  ✓ Multi-turn Conversations")
    print("  ✓ Recommendations (Content-based & Personalized)")
    print("  ✓ Trending Document Discovery")
    print("  ✓ Agentic AI Workflows (Multi-step task execution)")
    print("  ✓ User Interaction Tracking")


if __name__ == "__main__":
    main()
