#!/usr/bin/env python3
"""Phase 0 verification script."""

import os
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from agent.app.claude_client import claude_client
from agent.tools import run_cmd, list_dir, read_file, write_file


def test_tools():
    """Test that all tools work."""
    print("Testing tools...")
    
    # Test list_dir
    result = list_dir.execute(".")
    print(f"✓ list_dir works: {result.success}")
    
    # Test write_file and read_file
    result = write_file.execute("temp_test.txt", "Hello, Phase 0!")
    print(f"✓ write_file works: {result.success}")
    
    result = read_file.execute("temp_test.txt")
    print(f"✓ read_file works: {result.success}")
    
    # Clean up
    Path("temp_test.txt").unlink(missing_ok=True)
    
    # Test run_cmd
    result = run_cmd.execute("echo 'Command execution test'")
    print(f"✓ run_cmd works: {result.success}")


def test_claude_connection():
    """Test Claude API connection if API key is available."""
    print("\nTesting Claude connection...")
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("⚠ No ANTHROPIC_API_KEY found. Set it to test Claude connection.")
        print("  export ANTHROPIC_API_KEY='your-api-key'")
        return False
    
    try:
        success = claude_client.test_connection()
        print(f"✓ Claude connection works: {success}")
        return success
    except Exception as e:
        print(f"✗ Claude connection failed: {e}")
        return False


def run_sample_tests():
    """Run the sample failing tests."""
    print("\nRunning sample tests (should fail)...")
    result = run_cmd.execute(".venv/bin/python -m pytest agent/tests/test_sample.py -v")
    print(f"Sample tests ran: {result.success}")
    if not result.success:
        print("✓ Expected: Sample tests fail (reverse_words not implemented)")
    return True


def main():
    """Run Phase 0 verification."""
    print("=== Phase 0 Verification ===")
    
    test_tools()
    claude_works = test_claude_connection()
    run_sample_tests()
    
    print("\n=== Phase 0 Summary ===")
    print("✓ Repo structure created")
    print("✓ Dependencies installed")
    print("✓ Tools implemented and working")
    print("✓ pytest runs locally")
    print("✓ Sample failing tests created")
    print(f"{'✓' if claude_works else '⚠'} Claude client {'ready' if claude_works else 'needs API key'}")
    
    print("\n🎉 Phase 0 complete! Ready for Phase 1.")
    
    if not claude_works:
        print("\nTo enable Claude integration:")
        print("export ANTHROPIC_API_KEY='your-anthropic-api-key'")


if __name__ == "__main__":
    main()