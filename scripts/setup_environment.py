#!/usr/bin/env python3
"""
Setup script for Organization Simulator
"""

import os
import sys
from pathlib import Path


def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 9):
        print("❌ Python 3.9 or higher is required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")


def check_docker():
    """Check if Docker is installed"""
    import subprocess
    try:
        result = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"✓ Docker detected: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠️  Docker not found. Please install Docker:")
    print("   https://www.docker.com/get-started")
    return False


def create_env_file():
    """Create .env file from example"""
    env_file = Path(".env")
    example_file = Path(".env.example")
    
    if env_file.exists():
        print("✓ .env file already exists")
        return
    
    if example_file.exists():
        import shutil
        shutil.copy(example_file, env_file)
        print("✓ Created .env file from template")
        print("⚠️  Please edit .env and add your API keys")
    else:
        print("⚠️  .env.example not found")


def create_directories():
    """Create necessary directories"""
    from simulator.core.config import Config
    
    Config.ensure_directories()
    print("✓ Created necessary directories")


def main():
    """Run setup"""
    print("=" * 60)
    print("Organization Simulator - Setup")
    print("=" * 60)
    print()
    
    # Check Python version
    check_python_version()
    
    # Check Docker
    docker_ok = check_docker()
    
    # Create .env
    create_env_file()
    
    # Create directories
    create_directories()
    
    print()
    print("=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    print()
    
    if not docker_ok:
        print("⚠️  Install Docker before using the simulator")
        print()
    
    print("Next steps:")
    print("1. Edit .env and add your API keys (OPENAI_API_KEY or ANTHROPIC_API_KEY)")
    print("2. Install dependencies: pip install -r requirements.txt")
    print("3. Create your first simulation:")
    print("   python -m simulator create --template saas-startup --name my-company")
    print()
    print("For more information, see GETTING_STARTED.md")


if __name__ == "__main__":
    main()
