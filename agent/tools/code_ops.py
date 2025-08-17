"""Code operation tools like applying patches."""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from .base import Tool, ToolResult


class ApplyPatchTool(Tool):
    """Tool to apply unified diff patches to files."""
    
    @property
    def name(self) -> str:
        return "apply_patch"
    
    @property
    def description(self) -> str:
        return "Apply a unified diff patch to a file"
    
    def execute(self, patch_content: str, target_file: Optional[str] = None) -> ToolResult:
        """Apply a patch to a file or files."""
        try:
            # Create temporary patch file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.patch', delete=False) as patch_file:
                patch_file.write(patch_content)
                patch_file_path = patch_file.name
            
            try:
                # Apply the patch using git apply (more reliable than patch command)
                cmd = ["git", "apply", "--ignore-whitespace", patch_file_path]
                if target_file:
                    # If specific file is provided, ensure it exists
                    if not Path(target_file).exists():
                        return ToolResult(
                            success=False,
                            output="",
                            error=f"Target file does not exist: {target_file}"
                        )
                
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode == 0:
                    return ToolResult(
                        success=True,
                        output=f"Patch applied successfully. {result.stdout}".strip(),
                        metadata={"patch_size": len(patch_content)}
                    )
                else:
                    return ToolResult(
                        success=False,
                        output=result.stdout,
                        error=f"Failed to apply patch: {result.stderr}"
                    )
                    
            finally:
                # Clean up temporary patch file
                Path(patch_file_path).unlink(missing_ok=True)
                
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                output="",
                error="Patch application timed out"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error applying patch: {str(e)}"
            )


# Tool instance
apply_patch = ApplyPatchTool()