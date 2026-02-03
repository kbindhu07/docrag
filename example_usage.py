#!/usr/bin/env python
"""
Example usage script for DocRAG
Demonstrates how to use the RAG system with Endee
"""

import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from endee_manager.manager import EndeeManager
from rag_engine.rag import RAGEngine


def load_sample_documents():
    """Load sample documents for demonstration"""
    return [
        {
            "id": "doc1",
            "text": "Artificial Intelligence (AI) is the simulation of human intelligence by machines, especially computer systems. These processes include learning, reasoning, self-correction, and problem-solving. AI has applications in healthcare, finance, transportation, and many other sectors.",
            "metadata": {"source": "AI_basics", "category": "technology", "year": 2024}
        },
        {
            "id": "doc2",
            "text": "Machine Learning is a subset of artificial intelligence that focuses on the development of algorithms and statistical models that enable computers to improve their performance on a specific task through experience. There are three main types: supervised learning, unsupervised learning, and reinforcement learning.",
            "metadata": {"source": "ML_guide", "category": "technology", "year": 2024}
        },
        {
            "id": "doc3",
            "text": "Deep Learning is a technique used in machine learning that teaches computers to learn from experience and understand the world in terms of a hierarchy of concepts. It uses neural networks with multiple layers to process data and extract higher-level features from raw input.",
            "metadata": {"source": "DL_tutorial", "category": "technology", "year": 2024}
        },
        {
            "id": "doc4",
            "text": "Natural Language Processing (NLP) is a branch of artificial intelligence that helps computers understand, interpret, and generate human language. Applications include machine translation, sentiment analysis, chatbots, and information extraction from text documents.",
            "metadata": {"source": "NLP_overview", "category": "technology", "year": 2024}
        },
        {
            "id": "doc5",
            "text": "Computer Vision is an interdisciplinary scientific field that deals with how digital images and videos are processed by computers to gain high-level understanding. It aims to automate tasks that the human visual system can do, such as object detection, image segmentation, and facial recognition.",
            "metadata": {"source": "CV_basics", "category": "technology", "year": 2024}
        }
    ]


def main():
    """Main demonstration function"""
    print("=" * 60)
    print("DocRAG - RAG System with Endee Vector Database")
    print("=" * 60)
    print()
    
    # Initialize Endee Manager
    print("[1] Initializing Endee Manager...")
    endee_manager = EndeeManager(
        api_key=os.getenv("ENDEE_API_KEY", "demo-key"),
        api_url=os.getenv("ENDEE_API_URL", "https://api.endee.ai")
    )
    print("✓ Endee Manager initialized\n")
    
    # Create collection
    print("[2] Creating collection...")
    collection_result = endee_manager.create_collection("ai_knowledge_base")
    print(f"✓ Collection created: {collection_result['collection_name']}\n")
    
    # Load and ingest sample documents
    print("[3] Loading and ingesting sample documents...")
    documents = load_sample_documents()
    ingest_result = endee_manager.ingest_documents(documents)
    print(f"✓ Ingested {ingest_result['ingested_count']} documents")
    print(f"  Total documents in collection: {ingest_result['total_documents']}\n")
    
    # Embed documents
    print("[4] Embedding documents...")
    for doc in documents:
        endee_manager.embed_and_store(
            text=doc["text"],
            doc_id=doc["id"],
            metadata=doc.get("metadata")
        )
    print(f"✓ Embedded {len(documents)} documents\n")
    
    # Initialize RAG Engine
    print("[5] Initializing RAG Engine...")
    rag_engine = RAGEngine(endee_manager=endee_manager)
    print("✓ RAG Engine initialized\n")
    
    # Example queries
    print("[6] Processing example queries...")
    print("=" * 60)
    
    queries = [
        "What is artificial intelligence?",
        "Explain the difference between machine learning and deep learning",
        "What are applications of natural language processing?",
        "How does computer vision work?"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\nQuery {i}: {query}")
        print("-" * 60)
        
        result = rag_engine.process_query(
            query=query,
            top_k=3,
            include_sources=True
        )
        
        print(f"Answer: {result['answer']}\n")
        print(f"Retrieved documents: {result['retrieved_documents_count']}")
        
        if result.get('sources'):
            print("Sources:")
            for source in result['sources']:
                print(f"  - Doc ID: {source['doc_id']}")
                print(f"    Similarity: {source['similarity_score']:.2f}")
    
    # Get statistics
    print("\n" + "=" * 60)
    print("[7] Collection Statistics")
    print("=" * 60)
    stats = endee_manager.get_collection_stats()
    print(f"Collection Name: {stats['collection_name']}")
    print(f"Total Documents: {stats['total_documents']}")
    print(f"Total Embeddings: {stats['total_embeddings']}")
    print(f"API URL: {stats['api_url']}")
    
    # Get conversation history
    print("\n" + "=" * 60)
    print("[8] Conversation History")
    print("=" * 60)
    history = rag_engine.get_conversation_history()
    print(f"Total interactions: {len(history)}")
    
    # Export collection
    print("\n" + "=" * 60)
    print("[9] Exporting collection...")
    export_path = "data/exported_collection.json"
    export_result = endee_manager.export_collection(export_path)
    print(f"✓ Collection exported to {export_result['export_path']}\n")
    
    print("=" * 60)
    print("Demo completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
