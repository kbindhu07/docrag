"""
Recommendations Engine
Provides document recommendations based on user behavior and content similarity.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class RecommendationsEngine:
    """
    Generates recommendations based on user history and document similarity.
    """

    def __init__(self, endee_manager):
        """
        Initialize Recommendations Engine.
        
        Args:
            endee_manager: EndeeManager instance
        """
        self.endee_manager = endee_manager
        self.user_interactions = defaultdict(list)  # Track viewed/liked docs
        self.user_profiles = {}  # User preference profiles
        
        logger.info("Recommendations Engine initialized")

    def track_interaction(self, user_id: str, doc_id: str, interaction_type: str = "view", score: float = 1.0) -> None:
        """
        Track user interactions with documents.
        
        Args:
            user_id: User identifier
            doc_id: Document ID
            interaction_type: Type of interaction (view, like, search, share)
            score: Relevance score (0-1)
        """
        self.user_interactions[user_id].append({
            "doc_id": doc_id,
            "type": interaction_type,
            "score": score,
            "timestamp": datetime.now().isoformat()
        })
        
        # Update user profile
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {"interests": [], "doc_count": 0}
        
        self.user_profiles[user_id]["doc_count"] += 1
        logger.info(f"Tracked interaction: {user_id} - {doc_id} ({interaction_type})")

    def get_similar_documents(self, doc_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Get documents similar to a given document.
        Content-based recommendation.
        
        Args:
            doc_id: Reference document ID
            top_k: Number of recommendations
            
        Returns:
            List of similar documents
        """
        # Get the reference document
        all_docs = self.endee_manager.documents
        
        if doc_id not in all_docs:
            logger.warning(f"Document {doc_id} not found")
            return []
        
        ref_text = all_docs[doc_id].get("text", "")
        
        # Find similar documents using semantic search
        similar_docs = self.endee_manager.semantic_search(ref_text, top_k=top_k+1)
        
        # Filter out the reference document itself
        recommendations = [doc for doc in similar_docs if doc["doc_id"] != doc_id][:top_k]
        
        logger.info(f"Found {len(recommendations)} recommendations similar to {doc_id}")
        return recommendations

    def get_personalized_recommendations(self, user_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Get personalized recommendations based on user history.
        
        Args:
            user_id: User identifier
            top_k: Number of recommendations
            
        Returns:
            List of recommended documents
        """
        if user_id not in self.user_interactions or not self.user_interactions[user_id]:
            logger.warning(f"No interaction history for user {user_id}")
            return []
        
        # Get all docs user has interacted with
        user_docs = self.user_interactions[user_id]
        
        # Find liked/viewed docs with high scores
        viewed_docs = [d for d in user_docs if d["type"] in ["view", "like"]]
        
        if not viewed_docs:
            return []
        
        # Get the most recent high-scoring document as reference
        high_scored = sorted(viewed_docs, key=lambda x: x["score"], reverse=True)[0]
        ref_doc_id = high_scored["doc_id"]
        
        # Get similar documents
        recommendations = self.get_similar_documents(ref_doc_id, top_k=top_k)
        
        # Filter out already viewed docs
        viewed_doc_ids = {d["doc_id"] for d in viewed_docs}
        recommendations = [doc for doc in recommendations if doc["doc_id"] not in viewed_doc_ids]
        
        logger.info(f"Generated {len(recommendations)} personalized recommendations for user {user_id}")
        return recommendations

    def get_trending_documents(self, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Get trending documents based on interaction frequency.
        
        Args:
            top_k: Number of trending documents
            
        Returns:
            List of trending documents
        """
        # Count interactions per document
        doc_interaction_count = defaultdict(int)
        
        for user_interactions in self.user_interactions.values():
            for interaction in user_interactions:
                doc_interaction_count[interaction["doc_id"]] += 1
        
        if not doc_interaction_count:
            logger.warning("No interactions recorded yet")
            return []
        
        # Get top documents by interaction count
        trending_doc_ids = sorted(doc_interaction_count.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        trending_docs = []
        for doc_id, count in trending_doc_ids:
            if doc_id in self.endee_manager.documents:
                doc = self.endee_manager.documents[doc_id]
                trending_docs.append({
                    "doc_id": doc_id,
                    "text": doc.get("text", ""),
                    "metadata": doc.get("metadata", {}),
                    "interaction_count": count,
                    "popularity_score": count / max(len(self.user_interactions), 1)
                })
        
        logger.info(f"Found {len(trending_docs)} trending documents")
        return trending_docs

    def get_recommendation_context(self, user_id: str) -> Dict[str, Any]:
        """
        Get comprehensive recommendation context for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            Recommendation context
        """
        return {
            "user_id": user_id,
            "personalized": self.get_personalized_recommendations(user_id, top_k=3),
            "trending": self.get_trending_documents(top_k=3),
            "interaction_count": len(self.user_interactions.get(user_id, [])),
            "timestamp": datetime.now().isoformat()
        }

    def get_user_interaction_history(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get user's interaction history.
        
        Args:
            user_id: User identifier
            
        Returns:
            User interaction history
        """
        return self.user_interactions.get(user_id, [])
