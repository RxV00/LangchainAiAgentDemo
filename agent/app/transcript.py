"""Transcript recording and management system."""

import json
import os
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
import structlog

from .state import AgentState, Message

logger = structlog.get_logger()


class TranscriptManager:
    """Manages conversation transcripts and task artifacts."""
    
    def __init__(self, output_dir: str = "transcripts"):
        """Initialize transcript manager."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def save_transcript(self, state: AgentState) -> str:
        """Save complete task transcript."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"task_{state.task_id}_{timestamp}.json"
        filepath = self.output_dir / filename
        
        # Create transcript data
        transcript = {
            "task_info": {
                "task_id": state.task_id,
                "brief": state.brief,
                "status": state.status,
                "success": state.success,
                "final_result": state.final_result,
                "iterations": state.current_iteration,
                "timestamp": datetime.now().isoformat()
            },
            "conversation": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp,
                    "metadata": msg.metadata
                }
                for msg in state.messages
            ],
            "planning": {
                "acceptance_criteria": state.acceptance_criteria,
                "file_plan": state.file_plan
            },
            "implementation": {
                "code_changes": [
                    {
                        "file_path": change.file_path,
                        "diff": change.diff,
                        "description": change.description,
                        "applied": change.applied
                    }
                    for change in state.code_changes
                ]
            },
            "testing": {
                "test_results": [
                    {
                        "success": result.success,
                        "output": result.output,
                        "failed_tests": result.failed_tests,
                        "error_details": result.error_details
                    }
                    for result in state.test_results
                ]
            }
        }
        
        # Save to file
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(transcript, f, indent=2, ensure_ascii=False)
            
            logger.info("Transcript saved", 
                       task_id=state.task_id, 
                       filepath=str(filepath))
            
            return str(filepath)
            
        except Exception as e:
            logger.error("Failed to save transcript", 
                        task_id=state.task_id, 
                        error=str(e))
            raise
    
    def save_artifacts(self, state: AgentState) -> Dict[str, str]:
        """Save task artifacts (code changes, test outputs, etc.)."""
        artifacts = {}
        
        # Create artifacts directory for this task
        task_dir = self.output_dir / f"task_{state.task_id}_artifacts"
        task_dir.mkdir(exist_ok=True)
        
        try:
            # Save code changes
            if state.code_changes:
                changes_file = task_dir / "code_changes.txt"
                with open(changes_file, 'w') as f:
                    for i, change in enumerate(state.code_changes):
                        f.write(f"=== Change {i+1}: {change.description} ===\n")
                        f.write(f"File: {change.file_path}\n")
                        f.write(f"Applied: {change.applied}\n")
                        f.write(f"Diff:\n{change.diff}\n\n")
                
                artifacts["code_changes"] = str(changes_file)
            
            # Save test outputs
            if state.test_results:
                tests_file = task_dir / "test_results.txt"
                with open(tests_file, 'w') as f:
                    for i, result in enumerate(state.test_results):
                        f.write(f"=== Test Run {i+1} ===\n")
                        f.write(f"Success: {result.success}\n")
                        f.write(f"Failed Tests: {', '.join(result.failed_tests)}\n")
                        f.write(f"Output:\n{result.output}\n\n")
                
                artifacts["test_results"] = str(tests_file)
            
            # Save conversation summary
            summary_file = task_dir / "conversation_summary.md"
            with open(summary_file, 'w') as f:
                f.write(f"# Task: {state.brief}\n\n")
                f.write(f"**Status:** {state.status}\n")
                f.write(f"**Success:** {state.success}\n")
                f.write(f"**Iterations:** {state.current_iteration}\n\n")
                
                f.write("## Conversation Flow\n\n")
                for msg in state.messages:
                    f.write(f"### {msg.role.title()}\n")
                    f.write(f"*{msg.timestamp}*\n\n")
                    f.write(f"{msg.content}\n\n")
            
            artifacts["summary"] = str(summary_file)
            
            logger.info("Artifacts saved", 
                       task_id=state.task_id, 
                       artifacts_dir=str(task_dir))
            
            return artifacts
            
        except Exception as e:
            logger.error("Failed to save artifacts", 
                        task_id=state.task_id, 
                        error=str(e))
            raise
    
    def load_transcript(self, filepath: str) -> Dict[str, Any]:
        """Load a saved transcript."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error("Failed to load transcript", 
                        filepath=filepath, 
                        error=str(e))
            raise
    
    def list_transcripts(self) -> list:
        """List all saved transcripts."""
        transcripts = []
        
        for file_path in self.output_dir.glob("task_*.json"):
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    transcripts.append({
                        "filepath": str(file_path),
                        "task_id": data["task_info"]["task_id"],
                        "brief": data["task_info"]["brief"],
                        "status": data["task_info"]["status"],
                        "success": data["task_info"]["success"],
                        "timestamp": data["task_info"]["timestamp"]
                    })
            except Exception as e:
                logger.warning("Failed to read transcript", 
                              filepath=str(file_path), 
                              error=str(e))
        
        # Sort by timestamp (newest first)
        transcripts.sort(key=lambda x: x["timestamp"], reverse=True)
        return transcripts
    
    def print_summary(self, state: AgentState) -> None:
        """Print a human-readable task summary."""
        print(f"\n{'='*60}")
        print(f"TASK SUMMARY: {state.brief}")
        print(f"{'='*60}")
        print(f"Status: {state.status}")
        print(f"Success: {'✅' if state.success else '❌'}")
        print(f"Iterations: {state.current_iteration}")
        
        if state.final_result:
            print(f"Result: {state.final_result}")
        
        print(f"\nConversation ({len(state.messages)} messages):")
        for msg in state.messages:
            role_icon = {"planner": "📋", "coder": "💻", "reviewer": "🔍"}.get(msg.role, "💬")
            print(f"  {role_icon} {msg.role.title()}: {msg.content[:100]}...")
        
        if state.code_changes:
            print(f"\nCode Changes ({len(state.code_changes)}):")
            for i, change in enumerate(state.code_changes):
                status = "✅" if change.applied else "❌"
                print(f"  {status} {change.file_path}: {change.description}")
        
        if state.test_results:
            print(f"\nTest Results ({len(state.test_results)} runs):")
            for i, result in enumerate(state.test_results):
                status = "✅ PASS" if result.success else "❌ FAIL"
                print(f"  Run {i+1}: {status}")
                if result.failed_tests:
                    print(f"    Failed: {', '.join(result.failed_tests)}")
        
        print(f"{'='*60}\n")


# Global transcript manager instance
transcript_manager = TranscriptManager()