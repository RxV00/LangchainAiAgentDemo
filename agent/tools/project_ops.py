"""Project operation tools for creating and managing projects."""

import os
import subprocess
import json
from pathlib import Path
from typing import Dict, Any, Optional

from .base import Tool, ToolResult


class CreateDirectoryTool(Tool):
    """Tool to create directories."""
    
    @property
    def name(self) -> str:
        return "create_directory"
    
    @property
    def description(self) -> str:
        return "Create a directory and its parent directories"
    
    def execute(self, path: str, exist_ok: bool = True) -> ToolResult:
        """Create directory."""
        try:
            dir_path = Path(path)
            dir_path.mkdir(parents=True, exist_ok=exist_ok)
            
            return ToolResult(
                success=True,
                output=f"Directory created: {path}",
                metadata={"path": str(dir_path), "absolute_path": str(dir_path.absolute())}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error creating directory {path}: {str(e)}"
            )


class NpmInitTool(Tool):
    """Tool to initialize npm projects."""
    
    @property
    def name(self) -> str:
        return "npm_init"
    
    @property
    def description(self) -> str:
        return "Initialize a new npm project"
    
    def execute(
        self, 
        project_dir: str,
        name: str,
        description: str = "",
        author: str = "Claude Agent System"
    ) -> ToolResult:
        """Initialize npm project."""
        try:
            project_path = Path(project_dir)
            
            # Create package.json
            package_json = {
                "name": name,
                "version": "0.1.0",
                "description": description,
                "private": True,
                "scripts": {
                    "dev": "next dev",
                    "build": "next build",
                    "start": "next start",
                    "lint": "next lint",
                    "test": "jest",
                    "test:watch": "jest --watch"
                },
                "dependencies": {},
                "devDependencies": {}
            }
            
            package_json_path = project_path / "package.json"
            with open(package_json_path, 'w') as f:
                json.dump(package_json, f, indent=2)
            
            return ToolResult(
                success=True,
                output=f"npm project initialized in {project_dir}",
                metadata={"project_path": str(project_path), "package_json": package_json}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error initializing npm project: {str(e)}"
            )


class NpmInstallTool(Tool):
    """Tool to install npm packages."""
    
    @property
    def name(self) -> str:
        return "npm_install"
    
    @property
    def description(self) -> str:
        return "Install npm packages"
    
    def execute(
        self,
        project_dir: str,
        packages: list,
        dev: bool = False,
        timeout: int = 300
    ) -> ToolResult:
        """Install npm packages."""
        try:
            project_path = Path(project_dir)
            if not project_path.exists():
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Project directory does not exist: {project_dir}"
                )
            
            # Build npm install command
            cmd = ["npm", "install"]
            if dev:
                cmd.append("--save-dev")
            cmd.extend(packages)
            
            # Run npm install
            result = subprocess.run(
                cmd,
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                return ToolResult(
                    success=True,
                    output=f"Packages installed: {', '.join(packages)}\n{result.stdout}",
                    metadata={
                        "packages": packages,
                        "dev": dev,
                        "project_dir": str(project_path)
                    }
                )
            else:
                return ToolResult(
                    success=False,
                    output=result.stdout,
                    error=f"npm install failed: {result.stderr}"
                )
                
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                output="",
                error=f"npm install timed out after {timeout} seconds"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error installing packages: {str(e)}"
            )


class CreateNextJsProjectTool(Tool):
    """Tool to create a complete Next.js project."""
    
    @property
    def name(self) -> str:
        return "create_nextjs_project"
    
    @property
    def description(self) -> str:
        return "Create a complete Next.js project with TypeScript and Tailwind"
    
    def execute(
        self,
        project_name: str,
        parent_dir: str = ".",
        include_tailwind: bool = True
    ) -> ToolResult:
        """Create Next.js project."""
        try:
            parent_path = Path(parent_dir)
            project_path = parent_path / project_name
            
            # Create project directory
            project_path.mkdir(parents=True, exist_ok=True)
            
            # Initialize package.json
            npm_init = NpmInitTool()
            init_result = npm_init.execute(
                str(project_path),
                project_name,
                "Netflix clone built by Claude agents"
            )
            
            if not init_result.success:
                return init_result
            
            # Install Next.js dependencies
            dependencies = [
                "next@14",
                "react@18",
                "react-dom@18"
            ]
            
            if include_tailwind:
                dependencies.append("tailwindcss@3")
            
            dev_dependencies = [
                "typescript",
                "@types/node",
                "@types/react",
                "@types/react-dom",
                "eslint",
                "eslint-config-next",
                "jest",
                "@testing-library/react",
                "@testing-library/jest-dom"
            ]
            
            if include_tailwind:
                dev_dependencies.extend(["autoprefixer", "postcss"])
            
            npm_install = NpmInstallTool()
            
            # Install main dependencies
            deps_result = npm_install.execute(str(project_path), dependencies)
            if not deps_result.success:
                return deps_result
            
            # Install dev dependencies
            dev_result = npm_install.execute(str(project_path), dev_dependencies, dev=True)
            if not dev_result.success:
                return dev_result
            
            # Create basic project structure
            self._create_project_structure(project_path, include_tailwind)
            
            return ToolResult(
                success=True,
                output=f"Next.js project '{project_name}' created successfully at {project_path}",
                metadata={
                    "project_name": project_name,
                    "project_path": str(project_path),
                    "includes_tailwind": include_tailwind
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Error creating Next.js project: {str(e)}"
            )
    
    def _create_project_structure(self, project_path: Path, include_tailwind: bool):
        """Create the basic project structure."""
        
        # Create directories
        dirs = [
            "src/components",
            "src/pages",
            "src/styles",
            "src/types",
            "src/utils",
            "public"
        ]
        
        for dir_name in dirs:
            (project_path / dir_name).mkdir(parents=True, exist_ok=True)
        
        # Create tsconfig.json
        tsconfig = {
            "compilerOptions": {
                "target": "es5",
                "lib": ["dom", "dom.iterable", "es6"],
                "allowJs": True,
                "skipLibCheck": True,
                "strict": True,
                "forceConsistentCasingInFileNames": True,
                "noEmit": True,
                "esModuleInterop": True,
                "module": "esnext",
                "moduleResolution": "node",
                "resolveJsonModule": True,
                "isolatedModules": True,
                "jsx": "preserve",
                "incremental": True,
                "plugins": [{"name": "next"}],
                "paths": {"@/*": ["./src/*"]}
            },
            "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
            "exclude": ["node_modules"]
        }
        
        with open(project_path / "tsconfig.json", 'w') as f:
            json.dump(tsconfig, f, indent=2)
        
        # Create next.config.js
        next_config = '''/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    appDir: true,
  },
}

module.exports = nextConfig
'''
        
        with open(project_path / "next.config.js", 'w') as f:
            f.write(next_config)
        
        # Create Tailwind config if needed
        if include_tailwind:
            tailwind_config = '''/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
'''
            with open(project_path / "tailwind.config.js", 'w') as f:
                f.write(tailwind_config)
        
        # Create basic index page
        index_page = '''import { NextPage } from 'next';

const Home: NextPage = () => {
  return (
    <div className="min-h-screen bg-black text-white">
      <h1 className="text-4xl font-bold text-center py-20">
        Netflix Clone
      </h1>
      <p className="text-center text-gray-400">
        Built by Claude Agent System
      </p>
    </div>
  );
};

export default Home;
'''
        
        with open(project_path / "src/pages/index.tsx", 'w') as f:
            f.write(index_page)
        
        # Create global styles
        if include_tailwind:
            global_css = '''@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
'''
        else:
            global_css = '''body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background-color: #000;
  color: #fff;
}
'''
        
        with open(project_path / "src/styles/globals.css", 'w') as f:
            f.write(global_css)


# Tool instances
create_directory = CreateDirectoryTool()
npm_init = NpmInitTool()
npm_install = NpmInstallTool()
create_nextjs_project = CreateNextJsProjectTool()