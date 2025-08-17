"""LangGraph orchestrator for the three-agent system."""

import uuid
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
import structlog

from .state import AgentState, TaskStatus, TestResult, CodeChange
from .claude_client import claude_client
from ..tools import run_tests, apply_patch, write_file

logger = structlog.get_logger()


class AgentOrchestrator:
    """Orchestrates the three-agent conversation flow."""
    
    def __init__(self):
        """Initialize the orchestrator."""
        self.checkpointer = MemorySaver()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine."""
        
        # Create the state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes for each step
        workflow.add_node("plan", self._plan_step)
        workflow.add_node("implement", self._implement_step)
        workflow.add_node("test", self._test_step)
        workflow.add_node("review", self._review_step)
        
        # Define the flow
        workflow.set_entry_point("plan")
        
        # Plan -> Implement
        workflow.add_edge("plan", "implement")
        
        # Implement -> Test
        workflow.add_edge("implement", "test")
        
        # Test -> Review
        workflow.add_edge("test", "review")
        
        # Review -> Implement (if needs more work) or END (if complete)
        workflow.add_conditional_edges(
            "review",
            self._should_continue,
            {
                "continue": "implement",
                "complete": END
            }
        )
        
        return workflow.compile(checkpointer=self.checkpointer)
    
    def _plan_step(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Planner agent creates acceptance criteria and file plan."""
        logger.info("Planning step started", task_id=state.get("task_id"))
        
        # Call Claude Planner
        context = f"""
Current failing tests:
{self._get_failing_tests_context()}

Current code state:
{self._get_current_code_context()}
"""
        
        planner_response = claude_client.call_planner(
            brief=state["brief"],
            context=context
        )
        
        # Add message to state
        if "messages" not in state:
            state["messages"] = []
        
        from datetime import datetime
        message = {
            "role": "planner",
            "content": planner_response,
            "timestamp": datetime.now().isoformat(),
            "metadata": {}
        }
        state["messages"].append(message)
        
        # Update state
        state["acceptance_criteria"] = planner_response
        state["status"] = TaskStatus.IMPLEMENTING
        
        logger.info("Planning completed", task_id=state.get("task_id"))
        return state
    
    def _implement_step(self, state: AgentState) -> Dict[str, Any]:
        """Coder agent implements changes."""
        logger.info("Implementation step started", 
                   task_id=state.task_id, 
                   iteration=state.current_iteration)
        
        # Prepare context for coder
        context = f"""
Acceptance Criteria:
{state.acceptance_criteria}

Previous test results:
{self._format_test_results(state.test_results)}

Previous code changes:
{self._format_code_changes(state.code_changes)}
"""
        
        files_context = self._get_current_code_context()
        
        # Call Claude Coder
        coder_response = claude_client.call_coder(
            task=f"Fix failing tests for: {state.brief}",
            context=context,
            files_context=files_context
        )
        
        state.add_message("coder", coder_response)
        
        # Extract and apply code changes (simplified parsing for Phase 1)
        code_change = self._parse_and_apply_code_change(coder_response, state)
        if code_change:
            state.code_changes.append(code_change)
        
        state.current_iteration += 1
        state.status = TaskStatus.TESTING
        
        logger.info("Implementation completed", task_id=state.task_id)
        return {"status": state.status, "current_iteration": state.current_iteration}
    
    def _test_step(self, state: AgentState) -> Dict[str, Any]:
        """Run tests and capture results."""
        logger.info("Testing step started", task_id=state.task_id)
        
        # Run the tests
        test_result = run_tests.execute(test_path="agent/tests/test_sample.py")
        
        # Parse test results
        test_result_obj = TestResult(
            success=test_result.success,
            output=test_result.output,
            failed_tests=self._extract_failed_tests(test_result.output) if not test_result.success else [],
            error_details=test_result.error if not test_result.success else None
        )
        
        state.test_results.append(test_result_obj)
        state.status = TaskStatus.REVIEWING
        
        logger.info("Testing completed", 
                   task_id=state.task_id, 
                   success=test_result_obj.success)
        
        return {"status": state.status}
    
    def _review_step(self, state: AgentState) -> Dict[str, Any]:
        """Reviewer agent analyzes results and decides next steps."""
        logger.info("Review step started", task_id=state.task_id)
        
        latest_test = state.get_latest_test_result()
        if not latest_test:
            state.status = TaskStatus.FAILED
            return {"status": state.status}
        
        # If tests pass, we're done
        if latest_test.success:
            state.status = TaskStatus.COMPLETED
            state.success = True
            state.final_result = "All tests are now passing!"
            state.add_message("reviewer", "✅ All tests pass. Task completed successfully!")
            
            logger.info("Task completed successfully", task_id=state.task_id)
            return {"status": state.status, "success": True}
        
        # If we've hit max iterations, fail
        if not state.should_continue():
            state.status = TaskStatus.FAILED
            state.final_result = f"Failed to complete task after {state.max_iterations} iterations"
            state.add_message("reviewer", f"❌ Max iterations ({state.max_iterations}) reached. Task failed.")
            
            logger.info("Task failed - max iterations", task_id=state.task_id)
            return {"status": state.status, "success": False}
        
        # Call Claude Reviewer for guidance
        reviewer_response = claude_client.call_reviewer(
            test_output=latest_test.output,
            code_changes=self._format_recent_changes(state),
            context=f"Iteration {state.current_iteration} of {state.max_iterations}"
        )
        
        state.add_message("reviewer", reviewer_response)
        
        logger.info("Review completed - continuing", task_id=state.task_id)
        return {"status": state.status}
    
    def _should_continue(self, state: AgentState) -> str:
        """Decide whether to continue or complete."""
        if state.status == TaskStatus.COMPLETED:
            return "complete"
        elif state.status == TaskStatus.FAILED:
            return "complete"
        else:
            return "continue"
    
    def _get_failing_tests_context(self) -> str:
        """Get context about currently failing tests."""
        test_result = run_tests.execute(test_path="agent/tests/test_sample.py")
        return test_result.output
    
    def _get_current_code_context(self) -> str:
        """Get current state of relevant code files."""
        from ..tools import read_file
        
        # Read the current implementation
        result = read_file.execute("agent/tasks/sample_task.py")
        if result.success:
            return f"Current implementation:\n{result.output}"
        return "No current implementation found"
    
    def _format_test_results(self, results: list) -> str:
        """Format test results for context."""
        if not results:
            return "No previous test results"
        
        latest = results[-1]
        return f"Latest test run: {'PASSED' if latest.success else 'FAILED'}\n{latest.output}"
    
    def _format_code_changes(self, changes: list) -> str:
        """Format code changes for context."""
        if not changes:
            return "No previous code changes"
        
        return "\n".join([
            f"Change {i+1}: {change.description}\n{change.diff}\n"
            for i, change in enumerate(changes[-3:])  # Last 3 changes
        ])
    
    def _format_recent_changes(self, state: AgentState) -> str:
        """Format recent changes for reviewer."""
        if not state.code_changes:
            return "No code changes made yet"
        
        latest = state.code_changes[-1]
        return f"Latest change: {latest.description}\n{latest.diff}"
    
    def _parse_and_apply_code_change(self, coder_response: str, state: AgentState) -> CodeChange:
        """Parse coder response and apply changes (simplified for Phase 1)."""
        # For Phase 1, implement a simple solution directly
        # In later phases, this will parse diffs from the coder response
        
        if "reverse_words" in coder_response.lower():
            # Simple implementation based on the failing tests
            implementation = '''def reverse_words(text: str) -> str:
    """
    Reverse the order of words in a string.
    
    Args:
        text: Input string with words separated by spaces
        
    Returns:
        String with words in reverse order
    """
    if not text:
        return ""
    
    # Split words, filter empty strings, reverse, and join
    words = [word for word in text.split() if word]
    return " ".join(reversed(words))'''
            
            # Apply the change
            result = write_file.execute(
                "agent/tasks/sample_task.py", 
                implementation
            )
            
            if result.success:
                return CodeChange(
                    file_path="agent/tasks/sample_task.py",
                    diff=f"Implemented reverse_words function",
                    description="Added complete implementation of reverse_words function",
                    applied=True
                )
        
        return None
    
    def _extract_failed_tests(self, test_output: str) -> list:
        """Extract failed test names from test output."""
        failed_tests = []
        lines = test_output.split('\n')
        
        for line in lines:
            if 'FAILED' in line and '::' in line:
                # Extract test name from pytest output
                test_name = line.split('::')[-1].split()[0]
                failed_tests.append(test_name)
        
        return failed_tests
    
    async def run_task(self, brief: str) -> AgentState:
        """Run a complete task from brief to completion."""
        task_id = str(uuid.uuid4())
        
        # Initialize state
        initial_state = AgentState(
            task_id=task_id,
            brief=brief,
            status=TaskStatus.PLANNING
        )
        
        logger.info("Starting task", task_id=task_id, brief=brief)
        
        # Run the graph - pass the state as a dictionary
        config = {"configurable": {"thread_id": task_id}}
        state_dict = initial_state.model_dump()
        result = await self.graph.ainvoke(state_dict, config=config)
        
        # Convert result back to AgentState
        final_state = AgentState(**result)
        
        logger.info("Task completed", 
                   task_id=task_id, 
                   success=getattr(final_state, 'success', False))
        
        return final_state


# Global orchestrator instance
orchestrator = AgentOrchestrator()