"""Tests for Claude client functionality."""

import pytest
import os
from unittest.mock import patch, MagicMock

from agent.app.claude_client import ClaudeClient


def test_claude_client_initialization():
    """Test Claude client can be initialized."""
    # Test with mock API key
    with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
        client = ClaudeClient(api_key="test-key")
        assert client.api_key == "test-key"


def test_claude_connection_requires_api_key():
    """Test that Claude client requires valid API key."""
    # This test will be skipped if no real API key is available
    # It's mainly for documentation purposes in Phase 0
    
    if not os.getenv("ANTHROPIC_API_KEY"):
        pytest.skip("No ANTHROPIC_API_KEY environment variable set")
    
    client = ClaudeClient()
    # In a real environment with valid API key, this should work
    # For Phase 0, we're just testing the client can be instantiated
    assert client.client is not None