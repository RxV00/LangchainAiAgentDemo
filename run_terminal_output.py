#!/usr/bin/env python3
"""Simple script to run tests with full terminal output."""

import subprocess
import sys
from pathlib import Path


def run_with_output(command, description):
    """Run command and show output in terminal."""
    print(f"\n🔥 {description}")
    print("=" * (len(description) + 4))
    print(f"Command: {' '.join(command)}")
    print("-" * 50)
    
    # Run and show output in real-time
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True
    )
    
    # Print output line by line
    for line in process.stdout:
        print(line, end='')
    
    process.wait()
    
    print("-" * 50)
    result = "✅ SUCCESS" if process.returncode == 0 else "❌ FAILED"
    print(f"Result: {result}")
    
    return process.returncode == 0


def main():
    """Run various test commands with terminal output."""
    
    print("🚀 Live Terminal Output for Phase 1 Tests")
    print("=" * 50)
    
    # Change to project directory and use virtual environment python
    project_dir = Path(__file__).parent
    venv_python = project_dir / ".venv" / "bin" / "python"
    
    if venv_python.exists():
        python_cmd = str(venv_python)
        print(f"✅ Using virtual environment: {python_cmd}")
    else:
        python_cmd = sys.executable
        print(f"⚠️  Virtual environment not found, using: {python_cmd}")
    
    options = {
        "1": ("Sample Tests Only", [
            python_cmd, "-m", "pytest", 
            "agent/tests/test_sample.py", 
            "-v", "--tb=short", "--no-cov"
        ]),
        "2": ("All Tests (Minimal Coverage)", [
            python_cmd, "-m", "pytest", 
            "agent/tests/", 
            "-v", "--tb=short"
        ]),
        "3": ("All Tests (No Coverage)", [
            python_cmd, "-m", "pytest", 
            "agent/tests/", 
            "-v", "--tb=short", "--no-cov"
        ]),
        "4": ("Tool Tests Only", [
            python_cmd, "-m", "pytest", 
            "agent/tests/test_tools.py", 
            "-v", "--tb=short", "--no-cov"
        ]),
        "5": ("Phase 0 Verification", [
            python_cmd, "test_phase0.py"
        ]),
        "6": ("Full Agent Demo", [
            python_cmd, "run_live_demo.py", "--full"
        ]),
        "7": ("Quick Test Check", [
            python_cmd, "run_live_demo.py", "--quick"
        ])
    }
    
    print("\nChoose what to run:")
    for key, (desc, _) in options.items():
        print(f"  {key}. {desc}")
    
    choice = input(f"\nEnter choice (1-{len(options)}): ").strip()
    
    if choice in options:
        description, command = options[choice]
        success = run_with_output(command, description)
        
        if success:
            print(f"\n🎉 {description} completed successfully!")
        else:
            print(f"\n💥 {description} failed!")
            
    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()