"""State management for the agent orchestration."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class TaskStatus(str, Enum):
    """Task execution status."""
    PLANNING = "planning"
    IMPLEMENTING = "implementing"
    TESTING = "testing"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    FAILED = "failed"


class Message(BaseModel):
    """A message in the conversation between agents."""
    role: str  # "planner", "coder", "reviewer", "system"
    content: str
    timestamp: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TestResult(BaseModel):
    """Result from running tests."""
    success: bool
    output: str
    failed_tests: List[str] = Field(default_factory=list)
    error_details: Optional[str] = None


class CodeChange(BaseModel):
    """A code change made by the coder."""
    file_path: str
    diff: str
    description: str
    applied: bool = False


class AgentState(BaseModel):
    """State maintained throughout the agent conversation."""
    
    # Task information
    task_id: str
    brief: str
    status: TaskStatus = TaskStatus.PLANNING
    
    # Conversation history
    messages: List[Message] = Field(default_factory=list)
    
    # Planning outputs
    acceptance_criteria: Optional[str] = None
    file_plan: Optional[str] = None
    
    # Implementation tracking
    code_changes: List[CodeChange] = Field(default_factory=list)
    current_iteration: int = 0
    max_iterations: int = 5
    
    # Test results
    test_results: List[TestResult] = Field(default_factory=list)
    
    # Final outputs
    final_result: Optional[str] = None
    success: bool = False
    
    def add_message(self, role: str, content: str, **metadata) -> None:
        """Add a message to the conversation."""
        from datetime import datetime
        
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            metadata=metadata
        )
        self.messages.append(message)
    
    def get_messages_by_role(self, role: str) -> List[Message]:
        """Get all messages from a specific role."""
        return [msg for msg in self.messages if msg.role == role]
    
    def get_latest_test_result(self) -> Optional[TestResult]:
        """Get the most recent test result."""
        return self.test_results[-1] if self.test_results else None
    
    def is_complete(self) -> bool:
        """Check if the task is complete."""
        return self.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]
    
    def should_continue(self) -> bool:
        """Check if we should continue iterating."""
        if self.is_complete():
            return False
        if self.current_iteration >= self.max_iterations:
            return False
        return True