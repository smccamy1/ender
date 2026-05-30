"""
Modular Simulation Framework

Allows pluggable modules for domain-specific testing scenarios
(security, marketing, business process, etc.)
"""

from .base_module import BaseModule
from .registry import ModuleRegistry

__all__ = ['BaseModule', 'ModuleRegistry']
