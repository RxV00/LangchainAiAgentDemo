"""Tests for Netflix clone implementation."""

import pytest
import os
import subprocess
from pathlib import Path


def test_netflix_project_directory_exists():
    """Test that the Netflix clone project directory is created."""
    netflix_dir = Path("../netflix-clone")
    assert netflix_dir.exists(), "Netflix clone directory should be created"


def test_package_json_exists():
    """Test that package.json is created with correct dependencies."""
    package_json = Path("../netflix-clone/package.json")
    assert package_json.exists(), "package.json should exist"
    
    if package_json.exists():
        import json
        with open(package_json) as f:
            pkg = json.load(f)
        
        # Check for required dependencies
        assert "next" in pkg.get("dependencies", {}), "Next.js should be installed"
        assert "typescript" in pkg.get("devDependencies", {}), "TypeScript should be installed"
        assert "react" in pkg.get("dependencies", {}), "React should be installed"


def test_nextjs_config_exists():
    """Test that Next.js configuration files exist."""
    config_files = [
        "../netflix-clone/next.config.js",
        "../netflix-clone/tsconfig.json",
        "../netflix-clone/tailwind.config.js"
    ]
    
    for config_file in config_files:
        config_path = Path(config_file)
        assert config_path.exists(), f"{config_file} should exist"


def test_main_components_exist():
    """Test that main React components are created."""
    component_files = [
        "../netflix-clone/src/components/MovieCard.tsx",
        "../netflix-clone/src/components/MovieList.tsx", 
        "../netflix-clone/src/components/SearchBar.tsx",
        "../netflix-clone/src/pages/index.tsx"
    ]
    
    for component_file in component_files:
        component_path = Path(component_file)
        assert component_path.exists(), f"{component_file} should exist"


def test_movie_card_component_functionality():
    """Test that MovieCard component works correctly."""
    # This test will check if the component can render movie data
    # Will be implemented after the component is created
    pass


def test_search_functionality():
    """Test that search functionality works."""
    # This test will verify movie search and filtering
    # Will be implemented after search is created
    pass


def test_project_builds_successfully():
    """Test that the Next.js project builds without errors."""
    netflix_dir = Path("../netflix-clone")
    if netflix_dir.exists():
        # Try to build the project
        result = subprocess.run(
            ["npm", "run", "build"],
            cwd=netflix_dir,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, f"Project should build successfully. Error: {result.stderr}"


def test_project_starts_successfully():
    """Test that the development server can start."""
    netflix_dir = Path("../netflix-clone")
    if netflix_dir.exists():
        # Try to start dev server (will timeout quickly)
        result = subprocess.run(
            ["timeout", "5", "npm", "run", "dev"],
            cwd=netflix_dir,
            capture_output=True,
            text=True
        )
        # We expect timeout (124) or success (0), but not other errors
        assert result.returncode in [0, 124], f"Dev server should start. Error: {result.stderr}"