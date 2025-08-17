"""Claude client wrapper for the three agent roles."""

from typing import Optional, Dict, Any, List
from anthropic import Anthropic
from anthropic.types import Message
import structlog
import time
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import settings

logger = structlog.get_logger()


class ClaudeClient:
    """Wrapper for Anthropic Claude API with role-specific configurations."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Claude client."""
        self.api_key = api_key or settings.anthropic_api_key
        self.client = Anthropic(api_key=self.api_key)
        
    def test_connection(self) -> bool:
        """Test if the API key works and Claude is accessible."""
        try:
            response = self.client.messages.create(
                model=settings.planner_model,
                max_tokens=10,
                messages=[{"role": "user", "content": "Hello"}]
            )
            logger.info("Claude connection test successful", response_id=response.id)
            return True
        except Exception as e:
            logger.error("Claude connection test failed", error=str(e))
            return False
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        reraise=True
    )
    def call_planner(
        self, 
        brief: str, 
        context: Optional[str] = None,
        max_tokens: int = 2000  # Reduced to avoid context issues
    ) -> str:
        """Call Claude in Planner role with retry logic."""
        system_prompt = """You are Claude-Planner. Create a concise plan for this task:

1. List 3-5 key requirements
2. Identify main components needed
3. Suggest file structure
4. Keep response under 1000 words

Be specific but concise."""
        
        user_message = f"Brief: {brief}"
        if context:
            # Truncate context if too long
            context_truncated = context[:1000] + "..." if len(context) > 1000 else context
            user_message += f"\n\nContext: {context_truncated}"
        
        try:
            # Add small delay to avoid rate limiting
            time.sleep(1)
            
            response = self.client.messages.create(
                model=settings.planner_model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}]
            )
            
            logger.info("Planner response received", 
                       brief_length=len(brief),
                       response_length=len(response.content[0].text))
            
            return response.content[0].text
            
        except Exception as e:
            logger.error("Planner call failed", error=str(e), brief=brief)
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        reraise=True
    )
    def call_coder(
        self, 
        task: str, 
        context: str,
        files_context: Optional[str] = None,
        max_tokens: int = 2000  # Reduced
    ) -> str:
        """Call Claude in Coder role with retry logic."""
        system_prompt = """You are Claude-Coder. Write minimal code to complete this task:

1. Focus on one small component at a time
2. Write clean, functional code
3. Keep responses under 1000 words
4. Be specific and practical"""
        
        user_message = f"Task: {task}\n\nContext: {context[:800]}..."  # Truncate context
        if files_context:
            files_truncated = files_context[:500] + "..." if len(files_context) > 500 else files_context
            user_message += f"\n\nFiles: {files_truncated}"
        
        try:
            # Add delay to avoid rate limiting
            time.sleep(2)
            
            response = self.client.messages.create(
                model=settings.coder_model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}]
            )
            
            logger.info("Coder response received",
                       task_length=len(task),
                       response_length=len(response.content[0].text))
            
            return response.content[0].text
            
        except Exception as e:
            logger.error("Coder call failed", error=str(e), task=task)
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        reraise=True
    )
    def call_reviewer(
        self, 
        test_output: str,
        code_changes: Optional[str] = None,
        context: Optional[str] = None,
        max_tokens: int = 1500  # Reduced
    ) -> str:
        """Call Claude in Reviewer role with retry logic."""
        system_prompt = """You are Claude-Reviewer. Provide brief feedback:

1. Are tests passing? (Yes/No)
2. Any obvious issues?
3. Next steps if needed
4. Keep response under 500 words"""
        
        # Truncate inputs to avoid context length issues
        test_output_truncated = test_output[-1000:] if len(test_output) > 1000 else test_output
        user_message = f"Test Output:\n{test_output_truncated}"
        
        if code_changes:
            changes_truncated = code_changes[:300] + "..." if len(code_changes) > 300 else code_changes
            user_message += f"\n\nChanges:\n{changes_truncated}"
        if context:
            context_truncated = context[:200] + "..." if len(context) > 200 else context
            user_message += f"\n\nContext: {context_truncated}"
        
        try:
            # Add delay to avoid rate limiting
            time.sleep(1.5)
            
            response = self.client.messages.create(
                model=settings.reviewer_model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}]
            )
            
            logger.info("Reviewer response received",
                       output_length=len(test_output),
                       response_length=len(response.content[0].text))
            
            return response.content[0].text
            
        except Exception as e:
            logger.error("Reviewer call failed", error=str(e))
            raise


# Global client instance
claude_client = ClaudeClient()