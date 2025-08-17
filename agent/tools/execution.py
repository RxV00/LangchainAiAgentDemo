"""Execution tools for running commands and tests."""

import subprocess
import os
from pathlib import Path
from typing import List, Optional, Dict, Any

from .base import Tool, ToolResult


class RunCommandTool(Tool):
    """Tool to run shell commands."""
    
    @property
    def name(self) -> str:
        return "run_cmd"
    
    @property
    def description(self) -> str:
        return "Run a shell command"
    
    def execute(
        self, 
        command: str, 
        cwd: Optional[str] = None,
        timeout: int = 60,
        env: Optional[Dict[str, str]] = None
    ) -> ToolResult:
        """Run a shell command."""
        try:
            # Set working directory
            work_dir = Path(cwd) if cwd else Path.cwd()
            if not work_dir.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Working directory does not exist: {work_dir}"
                )
            
            # Prepare environment
            cmd_env = os.environ.copy()
            if env:
                cmd_env.update(env)
            
            # Run command
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                cwd=work_dir,
                env=cmd_env,
                timeout=timeout
            )
            
            # Combine stdout and stderr for output
            output = ""
            if result.stdout:
                output += f"STDOUT:\n{result.stdout}\n"
            if result.stderr:
                output += f"STDERR:\n{result.stderr}\n"
            
            return ToolResult(
                success=result.returncode == 0,
                output=output.strip(),
                error=None if result.returncode == 0 else f"Command failed with exit code {result.returncode}",
                metadata={
                    "command": command,
                    "exit_code": result.returncode,
                    "cwd": str(work_dir)
                }
            )
            
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                output="",
                error=f"Command timed out after {timeout} seconds"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error running command: {str(e)}"
            )


class RunTestsTool(Tool):
    """Tool to run pytest with specific configurations."""
    
    @property
    def name(self) -> str:
        return "run_tests"
    
    @property
    def description(self) -> str:
        return "Run pytest tests"
    
    def execute(
        self,
        test_path: Optional[str] = None,
        verbose: bool = True,
        coverage: bool = False,
        timeout: int = 120
    ) -> ToolResult:
        """Run tests using pytest."""
        try:
            # Build pytest command - use the virtual environment python
            import sys
            python_path = sys.executable
            cmd_parts = [python_path, "-m", "pytest"]
            
            if verbose:
                cmd_parts.append("-v")
            
            if coverage:
                cmd_parts.extend(["--cov=agent", "--cov-report=term-missing", "--cov-fail-under=0"])
            
            # Add test path if specified
            if test_path:
                if not Path(test_path).exists():
                    return ToolResult(
                        success=False,
                        output="",
                        error=f"Test path does not exist: {test_path}"
                    )
                cmd_parts.append(test_path)
            else:
                # Default to agent/tests directory
                cmd_parts.append("agent/tests")
            
            command = " ".join(cmd_parts)
            
            # Use the run_cmd tool
            run_cmd_tool = RunCommandTool()
            return run_cmd_tool.execute(command=command, timeout=timeout)
            
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error running tests: {str(e)}"
            )


# Tool instances
run_cmd = RunCommandTool()
run_tests = RunTestsTool()