"""
RAG Engine - Retrieval Augmented Generation
Combines document retrieval with LLM generation for answer synthesis.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import os

logger = logging.getLogger(__name__)


class RAGEngine:
    """
    Retrieval Augmented Generation engine using Endee for retrieval.
    """

    def __init__(self, endee_manager, llm_provider: str = "openai"):
        """
        Initialize RAG Engine.
        
        Args:
            endee_manager: EndeeManager instance
            llm_provider: LLM provider (openai, anthropic, etc.)
        """
        self.endee_manager = endee_manager
        self.llm_provider = llm_provider
        self.conversation_history = []
        
        logger.info(f"RAG Engine initialized with {llm_provider}")

    def process_query(
        self,
        query: str,
        top_k: int = 5,
        include_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Process a user query using RAG pipeline.
        
        Args:
            query: User query
            top_k: Number of relevant documents to retrieve
            include_sources: Whether to include source documents in response
            
        Returns:
            Generated answer with optional sources
        """
        # Step 1: Retrieve relevant documents
        retrieved_docs = self.endee_manager.semantic_search(query, top_k=top_k)
        
        if not retrieved_docs:
            return {
                "query": query,
                "answer": "No relevant documents found for your query.",
                "sources": [],
                "confidence": 0.0
            }
        
        # Step 2: Build context from retrieved documents
        context = self._build_context(retrieved_docs)
        
        # Step 3: Generate answer using LLM
        answer = self._generate_answer(query, context)
        
        # Step 4: Prepare response
        response = {
            "query": query,
            "answer": answer,
            "retrieved_documents_count": len(retrieved_docs),
            "timestamp": datetime.now().isoformat()
        }
        
        if include_sources:
            response["sources"] = [
                {
                    "doc_id": doc["doc_id"],
                    "similarity_score": doc["similarity_score"],
                    "metadata": doc["metadata"]
                }
                for doc in retrieved_docs
            ]
        
        # Add to conversation history
        self.conversation_history.append({
            "query": query,
            "answer": answer,
            "timestamp": datetime.now().isoformat()
        })
        
        logger.info(f"Query processed: {query[:50]}...")
        return response

    def multi_turn_conversation(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Support multi-turn conversations with context awareness.
        
        Args:
            query: Current query
            top_k: Number of relevant documents to retrieve
            
        Returns:
            Answer with conversation context
        """
        # Build context from conversation history
        conversation_context = self._get_conversation_context()
        
        # Enhance query with conversation context
        enhanced_query = f"{conversation_context}\n\nNew question: {query}" if conversation_context else query
        
        # Process with RAG
        result = self.process_query(enhanced_query, top_k=top_k)
        
        return result

    def _build_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """
        Build context string from retrieved documents.
        
        Args:
            retrieved_docs: List of retrieved documents
            
        Returns:
            Context string
        """
        context_parts = []
        
        for i, doc in enumerate(retrieved_docs, 1):
            context_parts.append(f"Document {i} (Relevance: {doc['similarity_score']:.2f}):")
            context_parts.append(doc["text"][:500])  # Truncate long texts
            context_parts.append("")
        
        return "\n".join(context_parts)

    def _generate_answer(self, query: str, context: str) -> str:
        """
        Generate answer using LLM.
        
        Args:
            query: User query
            context: Retrieved context
            
        Returns:
            Generated answer
        """
        # Check if OpenAI API key is available
        openai_api_key = os.getenv("OPENAI_API_KEY")
        
        if openai_api_key and self.llm_provider == "openai":
            return self._generate_with_openai(query, context, openai_api_key)
        else:
            # Fallback to simple answer generation
            return self._generate_simple_answer(query, context)

    def _generate_with_openai(self, query: str, context: str, api_key: str) -> str:
        """
        Generate answer using OpenAI API.
        
        Args:
            query: User query
            context: Retrieved context
            api_key: OpenAI API key
            
        Returns:
            Generated answer
        """
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=api_key)
            
            system_prompt = """You are a helpful assistant that answers questions based on provided documents.
Use the provided context to answer the question accurately and concisely.
If the context doesn't contain relevant information, say so clearly."""
            
            user_prompt = f"""Context:
{context}

Question: {query}

Please provide a clear and concise answer based on the context above."""
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._generate_simple_answer(query, context)

    def _generate_simple_answer(self, query: str, context: str) -> str:
        """
        Generate a simple answer by extracting relevant sentences.
        
        Args:
            query: User query
            context: Retrieved context
            
        Returns:
            Simple answer
        """
        sentences = context.split(".")
        query_terms = set(query.lower().split())
        
        # Score sentences by term overlap
        scored_sentences = []
        for sentence in sentences:
            sentence_terms = set(sentence.lower().split())
            score = len(query_terms & sentence_terms) / len(query_terms | sentence_terms) if (query_terms | sentence_terms) else 0
            if score > 0:
                scored_sentences.append((sentence.strip(), score))
        
        if not scored_sentences:
            return "I couldn't find specific information to answer your question based on the available documents."
        
        # Return top 2 scored sentences
        top_sentences = sorted(scored_sentences, key=lambda x: x[1], reverse=True)[:2]
        answer = ". ".join([s[0] for s in top_sentences]) + "."
        
        return answer if answer.strip() != "." else "No specific answer found in the context."

    def _get_conversation_context(self) -> str:
        """
        Get context from recent conversation history.
        
        Returns:
            Conversation context string
        """
        if not self.conversation_history:
            return ""
        
        # Use last 3 exchanges for context
        recent_history = self.conversation_history[-3:]
        context_parts = []
        
        for exchange in recent_history:
            context_parts.append(f"Q: {exchange['query']}")
            context_parts.append(f"A: {exchange['answer'][:200]}")
        
        return "\n".join(context_parts)

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """
        Get full conversation history.
        
        Returns:
            Conversation history
        """
        return self.conversation_history

    def clear_conversation_history(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")
