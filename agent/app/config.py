"""Configuration settings for the agent system."""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Claude API configuration
    anthropic_api_key: str = Field(default="", description="Anthropic API key for Claude")
    
    # Model configurations
    planner_model: str = Field(default="claude-3-5-sonnet-20241022", description="Model for Planner agent")
    coder_model: str = Field(default="claude-3-5-sonnet-20241022", description="Model for Coder agent") 
    reviewer_model: str = Field(default="claude-3-5-sonnet-20241022", description="Model for Reviewer agent")
    
    # Execution settings
    max_retries: int = Field(default=3, description="Maximum retry attempts for failed operations")
    timeout_seconds: int = Field(default=120, description="Default timeout for operations")
    
    # Working directory
    workspace_dir: str = Field(default=".", description="Working directory for code operations")
    
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


# Global settings instance
settings = Settings()