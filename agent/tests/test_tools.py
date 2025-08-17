"""Tests for the tool implementations."""

import pytest
import tempfile
from pathlib import Path

from agent.tools import read_file, write_file, list_dir, run_cmd


def test_write_and_read_file():
    """Test file write and read operations."""
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = Path(temp_dir) / "test.txt"
        content = "Hello, world!"
        
        # Test write
        result = write_file.execute(file_path=str(file_path), content=content)
        assert result.success
        assert "written successfully" in result.output
        
        # Test read
        result = read_file.execute(file_path=str(file_path))
        assert result.success
        assert result.output == content


def test_list_directory():
    """Test directory listing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create some test files
        (Path(temp_dir) / "file1.txt").write_text("content1")
        (Path(temp_dir) / "file2.py").write_text("print('hello')")
        (Path(temp_dir) / "subdir").mkdir()
        
        # Test listing
        result = list_dir.execute(dir_path=temp_dir)
        assert result.success
        assert "[FILE] file1.txt" in result.output
        assert "[FILE] file2.py" in result.output
        assert "[DIR] subdir" in result.output


def test_run_command():
    """Test command execution."""
    # Test successful command
    result = run_cmd.execute(command="echo 'Hello, World!'")
    assert result.success
    assert "Hello, World!" in result.output
    
    # Test failed command
    result = run_cmd.execute(command="false")  # Command that always fails
    assert not result.success
    assert result.metadata["exit_code"] == 1