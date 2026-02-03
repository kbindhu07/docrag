#!/usr/bin/env python
"""
Test script - Recommendations & Agent Features
"""
import sys
sys.path.insert(0, 'src')

from endee_manager.manager import EndeeManager
from rag_engine.rag import RAGEngine
from rag_engine.recommendations import RecommendationsEngine
from rag_engine.agent import Agent


def main():
    print("="*70)
    print("DocRAG - NEW FEATURES: Recommendations & Agent Workflows")
    print("="*70)
    
    # Initialize
    print("\n[SETUP]")
    endee = EndeeManager(api_key='demo')
    rag = RAGEngine(endee_manager=endee)
    recs = RecommendationsEngine(endee_manager=endee)
    agent = Agent(endee_manager=endee, rag_engine=rag)
    print("✓ All components initialized")
    
    # Load sample data
    docs = [
        {'id': 'doc1', 'text': 'Artificial Intelligence (AI) is the simulation of human intelligence by machines.'},
        {'id': 'doc2', 'text': 'Machine Learning is a subset of AI focused on algorithms and statistical models.'},
        {'id': 'doc3', 'text': 'Deep Learning uses artificial neural networks to learn hierarchically.'},
        {'id': 'doc4', 'text': 'Natural Language Processing (NLP) helps computers understand human language.'},
        {'id': 'doc5', 'text': 'Computer Vision processes images to gain high-level understanding.'},
    ]
    
    endee.create_collection('ai_knowledge')
    endee.ingest_documents(docs)
    for doc in docs:
        endee.embed_and_store(doc['text'], doc['id'], {})
    print(f"✓ Ingested {len(docs)} documents")
    
    # ============= FEATURE 1: RECOMMENDATIONS =============
    print("\n" + "="*70)
    print("FEATURE 1: RECOMMENDATIONS ENGINE")
    print("="*70)
    
    print("\n[1.1] Tracking user interactions...")
    recs.track_interaction('user_alice', 'doc1', 'view', 0.9)
    recs.track_interaction('user_alice', 'doc2', 'like', 0.95)
    recs.track_interaction('user_alice', 'doc3', 'view', 0.85)
    recs.track_interaction('user_bob', 'doc1', 'view', 0.8)
    recs.track_interaction('user_bob', 'doc4', 'like', 0.92)
    recs.track_interaction('user_bob', 'doc5', 'view', 0.88)
    print("✓ Tracked 6 user interactions")
    
    print("\n[1.2] Getting similar documents (content-based)...")
    similar = recs.get_similar_documents('doc1', top_k=2)
    print(f"Documents similar to 'doc1' (AI):")
    for doc in similar:
        print(f"  - {doc['doc_id']}: {doc['text'][:50]}... (similarity: {doc['similarity_score']:.2f})")
    
    print("\n[1.3] Getting personalized recommendations for user_alice...")
    personal = recs.get_personalized_recommendations('user_alice', top_k=3)
    print(f"Personalized for user_alice (based on history):")
    for doc in personal:
        print(f"  - {doc['doc_id']}: {doc['text'][:50]}... (similarity: {doc['similarity_score']:.2f})")
    
    print("\n[1.4] Getting trending documents...")
    trending = recs.get_trending_documents(top_k=3)
    print(f"Trending documents (by interaction count):")
    for doc in trending:
        print(f"  - {doc['doc_id']}: {doc['text'][:40]}... ({doc['interaction_count']} interactions)")
    
    print("\n[1.5] User context for recommendations...")
    context = recs.get_recommendation_context('user_alice')
    print(f"user_alice context:")
    print(f"  - Total interactions: {context['interaction_count']}")
    print(f"  - Personalized recommendations: {len(context['personalized'])}")
    print(f"  - Trending documents: {len(context['trending'])}")
    
    # ============= FEATURE 2: AGENT WORKFLOWS =============
    print("\n" + "="*70)
    print("FEATURE 2: AGENTIC AI WORKFLOWS")
    print("="*70)
    
    agent_queries = [
        "Explain the difference between machine learning and deep learning",
        "What is the relationship between AI and NLP?",
    ]
    
    for i, query in enumerate(agent_queries, 1):
        print(f"\n[2.{i}] Executing agent workflow: '{query}'")
        print("-" * 70)
        
        workflow = agent.execute_workflow(query, max_steps=5)
        
        print(f"✓ Workflow completed")
        print(f"  - Steps executed: {workflow['steps_executed']}")
        print(f"  - Query complexity: {workflow['plan']['complexity']}")
        print(f"\n  Execution plan:")
        for step in workflow['plan']['steps'][:4]:
            print(f"    {step['step_number']}. {step['action'].upper()} - {step['description']}")
        
        print(f"\n  Final answer:")
        answer = workflow['final_answer']
        print(f"    {answer[:200]}...")
    
    # ============= SUMMARY =============
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    stats = endee.get_collection_stats()
    rag_hist = rag.get_conversation_history()
    workflows = agent.get_workflow_history()
    alice_hist = recs.get_user_interaction_history('user_alice')
    bob_hist = recs.get_user_interaction_history('user_bob')
    
    print(f"\nDocument Management:")
    print(f"  - Total documents: {stats['total_documents']}")
    print(f"  - Embeddings stored: {stats['total_embeddings']}")
    
    print(f"\nRAG Pipeline:")
    print(f"  - Conversation interactions: {len(rag_hist)}")
    
    print(f"\nRecommendations Engine:")
    print(f"  - user_alice interactions: {len(alice_hist)}")
    print(f"  - user_bob interactions: {len(bob_hist)}")
    
    print(f"\nAgent Workflows:")
    print(f"  - Workflows executed: {len(workflows)}")
    
    # ============= COMPLETION =============
    print("\n" + "="*70)
    print("✓ NEW FEATURES SUCCESSFULLY DEMONSTRATED!")
    print("="*70)
    
    print("\nImplemented Features:")
    print("  ✓ Semantic Search (Endee integration)")
    print("  ✓ RAG (Retrieval Augmented Generation)")
    print("  ✓ Recommendations (Content-based, Personalized, Trending)")
    print("  ✓ User Interaction Tracking")
    print("  ✓ Agentic AI Workflows (Multi-step task execution)")
    
    print("\nNew API Endpoints Added:")
    print("  - /recommendations/track-interaction")
    print("  - /recommendations/similar/{doc_id}")
    print("  - /recommendations/personalized/{user_id}")
    print("  - /recommendations/trending")
    print("  - /recommendations/user-context/{user_id}")
    print("  - /agent/execute-workflow")
    print("  - /agent/workflow-history")
    print("  - /agent/action-log")
    print("  - /agent/clear-history")
    
    print("\nIntegration Files:")
    print("  - src/rag_engine/recommendations.py (NEW)")
    print("  - src/rag_engine/agent.py (NEW)")
    print("  - src/api/main.py (UPDATED)")


if __name__ == "__main__":
    main()
