"""
Configuration management
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """Global configuration"""
    
    # Base paths
    ROOT_DIR = Path(__file__).parent.parent.parent
    SIMULATIONS_DIR = ROOT_DIR / "simulations"
    TEMPLATES_DIR = ROOT_DIR / "templates"
    AGENTS_DIR = ROOT_DIR / "agents"
    
    # AI Model configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    DEFAULT_AI_MODEL = os.getenv("DEFAULT_AI_MODEL", "gpt-4")
    
    # Docker configuration
    DOCKER_NETWORK = "simulator-network"
    DOCKER_REGISTRY = os.getenv("DOCKER_REGISTRY", "")
    
    # Simulation defaults
    DEFAULT_SIMULATION_TIMEOUT = 300  # seconds
    DEFAULT_PORT_RANGE_START = 8000
    DEFAULT_PORT_RANGE_END = 9000
    
    @classmethod
    def ensure_directories(cls):
        """Ensure all required directories exist"""
        cls.SIMULATIONS_DIR.mkdir(exist_ok=True)
        cls.TEMPLATES_DIR.mkdir(exist_ok=True)
        cls.AGENTS_DIR.mkdir(exist_ok=True)
    
    @classmethod
    def get_simulation_dir(cls, name: str) -> Path:
        """Get the directory path for a simulation"""
        return cls.SIMULATIONS_DIR / name
    
    @classmethod
    def get_template_dir(cls, template: str) -> Path:
        """Get the directory path for a template"""
        return cls.TEMPLATES_DIR / template
