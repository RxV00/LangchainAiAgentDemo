"""File operation tools."""

import os
from pathlib import Path
from typing import List, Optional

from .base import Tool, ToolResult


class ReadFileTool(Tool):
    """Tool to read file contents."""
    
    @property
    def name(self) -> str:
        return "read_file"
    
    @property
    def description(self) -> str:
        return "Read contents of a file"
    
    def execute(self, file_path: str) -> ToolResult:
        """Read file contents."""
        try:
            path = Path(file_path)
            if not path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"File does not exist: {file_path}"
                )
            
            content = path.read_text(encoding="utf-8")
            return ToolResult(
                success=True,
                output=content,
                metadata={"file_path": str(path), "size": len(content)}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error reading file {file_path}: {str(e)}"
            )


class WriteFileTool(Tool):
    """Tool to write file contents."""
    
    @property
    def name(self) -> str:
        return "write_file"
    
    @property
    def description(self) -> str:
        return "Write contents to a file"
    
    def execute(self, file_path: str, content: str, create_dirs: bool = True) -> ToolResult:
        """Write content to file."""
        try:
            path = Path(file_path)
            
            if create_dirs:
                path.parent.mkdir(parents=True, exist_ok=True)
            
            path.write_text(content, encoding="utf-8")
            return ToolResult(
                success=True,
                output=f"File written successfully: {file_path}",
                metadata={"file_path": str(path), "size": len(content)}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error writing file {file_path}: {str(e)}"
            )


class ListDirTool(Tool):
    """Tool to list directory contents."""
    
    @property
    def name(self) -> str:
        return "list_dir"
    
    @property
    def description(self) -> str:
        return "List contents of a directory"
    
    def execute(self, dir_path: str = ".", include_hidden: bool = False) -> ToolResult:
        """List directory contents."""
        try:
            path = Path(dir_path)
            if not path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Directory does not exist: {dir_path}"
                )
            
            if not path.is_dir():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Path is not a directory: {dir_path}"
                )
            
            items = []
            for item in path.iterdir():
                if not include_hidden and item.name.startswith('.'):
                    continue
                items.append({
                    "name": item.name,
                    "type": "dir" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else None
                })
            
            output = "\n".join([
                f"{'[DIR]' if item['type'] == 'dir' else '[FILE]'} {item['name']}"
                for item in sorted(items, key=lambda x: (x['type'], x['name']))
            ])
            
            return ToolResult(
                success=True,
                output=output,
                metadata={"dir_path": str(path), "item_count": len(items)}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error listing directory {dir_path}: {str(e)}"
            )


# Tool instances
read_file = ReadFileTool()
write_file = WriteFileTool()
list_dir = ListDirTool()