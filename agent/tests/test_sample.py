"""Sample test that will initially fail - for Phase 0 verification."""

import pytest
from agent.tasks.sample_task import reverse_words


def test_reverse_words_basic():
    """Test basic word reversal functionality."""
    # This test will fail initially as reverse_words function doesn't exist yet
    result = reverse_words("hello world")
    assert result == "world hello"


def test_reverse_words_single_word():
    """Test single word reversal."""
    result = reverse_words("hello")
    assert result == "hello"


def test_reverse_words_empty():
    """Test empty string handling."""
    result = reverse_words("")
    assert result == ""


def test_reverse_words_multiple_spaces():
    """Test handling of multiple spaces."""
    result = reverse_words("hello   world   test")
    assert result == "test world hello"