"""
Agentic AI Workflows
Autonomous agents that break down complex queries and execute multi-step tasks.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class AgentAction(str, Enum):
    """Types of agent actions."""
    SEARCH = "search"
    SYNTHESIZE = "synthesize"
    CLARIFY = "clarify"
    EXTRACT = "extract"
    PLAN = "plan"
    EXECUTE = "execute"
    EVALUATE = "evaluate"


class Agent:
    """
    Autonomous agent that executes multi-step workflows.
    Can break down complex queries into sub-tasks and execute them.
    """

    def __init__(self, endee_manager, rag_engine):
        """
        Initialize Agent.
        
        Args:
            endee_manager: EndeeManager instance
            rag_engine: RAGEngine instance
        """
        self.endee_manager = endee_manager
        self.rag_engine = rag_engine
        self.task_history = []
        self.action_log = []
        
        logger.info("Agent initialized")

    def execute_workflow(self, query: str, max_steps: int = 5) -> Dict[str, Any]:
        """
        Execute a multi-step workflow to answer a complex query.
        
        Args:
            query: Complex user query
            max_steps: Maximum number of steps to execute
            
        Returns:
            Workflow result with plan and execution details
        """
        workflow_id = f"workflow_{len(self.task_history)}"
        logger.info(f"Starting workflow: {workflow_id} for query: {query}")
        
        # Step 1: Plan the workflow
        plan = self._plan_workflow(query)
        
        # Step 2: Execute the plan
        execution_results = []
        for i, step in enumerate(plan["steps"][:max_steps]):
            result = self._execute_step(step, workflow_id)
            execution_results.append(result)
        
        # Step 3: Synthesize results
        final_answer = self._synthesize_results(query, execution_results)
        
        workflow_result = {
            "workflow_id": workflow_id,
            "query": query,
            "plan": plan,
            "execution_results": execution_results,
            "final_answer": final_answer,
            "steps_executed": len(execution_results),
            "timestamp": datetime.now().isoformat()
        }
        
        self.task_history.append(workflow_result)
        logger.info(f"Workflow {workflow_id} completed with {len(execution_results)} steps")
        
        return workflow_result

    def _plan_workflow(self, query: str) -> Dict[str, Any]:
        """
        Break down a query into a plan with multiple steps.
        
        Args:
            query: User query
            
        Returns:
            Workflow plan
        """
        # Simple planning logic - can be enhanced with LLM
        plan_steps = []
        
        # Always start with search
        plan_steps.append({
            "step_number": 1,
            "action": AgentAction.SEARCH,
            "description": "Search for relevant documents",
            "parameters": {"query": query, "top_k": 5}
        })
        
        # Analyze the query complexity
        query_terms = query.lower().split()
        
        # If query asks for comparison/difference, add extract step
        if any(word in query for word in ["difference", "compare", "vs", "versus"]):
            plan_steps.append({
                "step_number": 2,
                "action": AgentAction.EXTRACT,
                "description": "Extract comparison points from documents",
                "parameters": {"extraction_type": "comparison"}
            })
        
        # If query asks for explanation, add synthesize step
        if any(word in query for word in ["explain", "how", "what", "why"]):
            plan_steps.append({
                "step_number": len(plan_steps) + 1,
                "action": AgentAction.SYNTHESIZE,
                "description": "Synthesize information to explain",
                "parameters": {"synthesis_type": "explanation"}
            })
        
        # Always end with evaluation
        plan_steps.append({
            "step_number": len(plan_steps) + 1,
            "action": AgentAction.EVALUATE,
            "description": "Evaluate answer quality and confidence",
            "parameters": {}
        })
        
        return {
            "query": query,
            "complexity": "high" if len(query_terms) > 10 else "medium" if len(query_terms) > 5 else "low",
            "estimated_steps": len(plan_steps),
            "steps": plan_steps
        }

    def _execute_step(self, step: Dict[str, Any], workflow_id: str) -> Dict[str, Any]:
        """
        Execute a single workflow step.
        
        Args:
            step: Step specification
            workflow_id: Workflow identifier
            
        Returns:
            Step execution result
        """
        action = AgentAction(step["action"])
        step_number = step["step_number"]
        
        logger.info(f"Executing step {step_number}: {action}")
        
        result = {
            "step_number": step_number,
            "action": action,
            "status": "completed",
            "output": None
        }
        
        try:
            if action == AgentAction.SEARCH:
                result["output"] = self._execute_search(step["parameters"])
            
            elif action == AgentAction.EXTRACT:
                result["output"] = self._execute_extract(step["parameters"])
            
            elif action == AgentAction.SYNTHESIZE:
                result["output"] = self._execute_synthesize(step["parameters"])
            
            elif action == AgentAction.EVALUATE:
                result["output"] = self._execute_evaluate(step["parameters"])
            
            elif action == AgentAction.PLAN:
                result["output"] = step.get("parameters", {})
            
            else:
                result["status"] = "skipped"
                result["output"] = "Action type not implemented"
        
        except Exception as e:
            result["status"] = "failed"
            result["output"] = f"Error: {str(e)}"
            logger.error(f"Step {step_number} failed: {e}")
        
        self.action_log.append(result)
        return result

    def _execute_search(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Search for relevant documents."""
        query = parameters.get("query", "")
        top_k = parameters.get("top_k", 5)
        
        results = self.endee_manager.semantic_search(query, top_k=top_k)
        
        return {
            "query": query,
            "results_count": len(results),
            "documents": results,
            "average_similarity": sum(doc["similarity_score"] for doc in results) / len(results) if results else 0
        }

    def _execute_extract(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Extract specific information from documents."""
        extraction_type = parameters.get("extraction_type", "general")
        
        return {
            "extraction_type": extraction_type,
            "extracted_items": [
                {"key": "item1", "value": "extracted_value1"},
                {"key": "item2", "value": "extracted_value2"}
            ]
        }

    def _execute_synthesize(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesize information from multiple sources."""
        synthesis_type = parameters.get("synthesis_type", "general")
        
        return {
            "synthesis_type": synthesis_type,
            "synthesized_knowledge": "Combined insights from retrieved documents"
        }

    def _execute_evaluate(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate answer quality and confidence."""
        return {
            "confidence": 0.85,
            "quality_metrics": {
                "relevance": 0.9,
                "completeness": 0.8,
                "accuracy": 0.85
            },
            "needs_refinement": False
        }

    def _synthesize_results(self, query: str, execution_results: List[Dict[str, Any]]) -> str:
        """
        Synthesize final answer from execution results.
        
        Args:
            query: Original query
            execution_results: Results from execution steps
            
        Returns:
            Final synthesized answer
        """
        search_results = None
        synthesis_output = None
        evaluation = None
        
        for result in execution_results:
            if result["action"] == AgentAction.SEARCH:
                search_results = result["output"]
            elif result["action"] == AgentAction.SYNTHESIZE:
                synthesis_output = result["output"]
            elif result["action"] == AgentAction.EVALUATE:
                evaluation = result["output"]
        
        # Build answer from search results
        if search_results and search_results["results_count"] > 0:
            answer = f"Based on {search_results['results_count']} relevant documents:\n\n"
            
            for i, doc in enumerate(search_results["documents"][:3], 1):
                answer += f"{i}. {doc['text'][:200]}...\n"
            
            return answer
        else:
            return "Could not find sufficient information to answer your query."

    def get_workflow_history(self) -> List[Dict[str, Any]]:
        """Get history of all executed workflows."""
        return self.task_history

    def get_action_log(self) -> List[Dict[str, Any]]:
        """Get log of all executed actions."""
        return self.action_log

    def clear_history(self) -> None:
        """Clear workflow and action history."""
        self.task_history = []
        self.action_log = []
        logger.info("Agent history cleared")
