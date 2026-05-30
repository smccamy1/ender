"""
Base Module Interface

All simulation modules must inherit from this base class
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Type
from pathlib import Path
from pydantic import BaseModel
from dataclasses import dataclass
from enum import Enum


class ExecutionMode(Enum):
    """Scenario execution modes"""
    SYNCHRONOUS = "synchronous"    # Block until complete (< 5 min)
    ASYNCHRONOUS = "asynchronous"  # Return execution_id immediately
    CONTINUOUS = "continuous"      # Always-on monitoring


class ExecutionStatus(Enum):
    """Scenario execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class ServiceDefinition:
    """Definition of a Docker service needed by a module"""
    name: str                          # Service name (e.g., "security-web-app")
    image: str                         # Docker image
    build_context: Optional[str] = None  # Path to build context if building
    dockerfile: Optional[str] = None   # Dockerfile name (default: Dockerfile)
    ports: Optional[Dict[str, str]] = None  # Port mappings {"8081": "80"}
    environment: Optional[Dict[str, str]] = None  # Environment variables
    networks: Optional[List[str]] = None  # Docker networks
    depends_on: Optional[List[str]] = None  # Service dependencies
    volumes: Optional[List[str]] = None  # Volume mounts
    healthcheck: Optional[str] = None  # Health check endpoint path
    command: Optional[str] = None      # Override command


class BaseModule(ABC):
    """Base class for all simulation modules"""
    
    def __init__(self, simulation_path: Path, config: Dict[str, Any]):
        """
        Initialize module
        
        Args:
            simulation_path: Path to simulation directory
            config: Module-specific configuration
        """
        self.simulation_path = simulation_path
        self.config = config
        self.enabled = config.get('enabled', True)
        self._load_simulation_data()
    
    def _load_simulation_data(self):
        """Load simulation.json data"""
        import json
        config_file = self.simulation_path / "simulation.json"
        if config_file.exists():
            with open(config_file, 'r') as f:
                self.simulation_data = json.load(f)
        else:
            self.simulation_data = {}
    
    @property
    @abstractmethod
    def module_id(self) -> str:
        """Unique module identifier (e.g., 'security', 'marketing')"""
        pass
    
    @property
    @abstractmethod
    def module_name(self) -> str:
        """Human-readable module name"""
        pass
    
    @property
    @abstractmethod
    def module_version(self) -> str:
        """Module version"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Module description"""
        pass
    
    @abstractmethod
    def get_required_components(self) -> List[str]:
        """
        Return list of required simulation components
        
        Returns:
            List of component names (e.g., ['auth_system', 'user_database'])
        """
        pass
    
    @abstractmethod
    def get_tech_stack_extensions(self) -> List[Dict[str, Any]]:
        """
        Return tech stack components to add to simulation
        
        Returns:
            List of tech component definitions
        """
        pass
    
    @abstractmethod
    def extend_simulation_data(self, simulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extend simulation data structure with module-specific data
        
        Args:
            simulation_data: Current simulation data
            
        Returns:
            Extended simulation data
        """
        pass
    
    @abstractmethod
    def get_available_scenarios(self) -> List[Dict[str, Any]]:
        """
        Return list of available scenarios this module provides
        
        Returns:
            List of scenario definitions with id, name, description
        """
        pass
    
    @abstractmethod
    def run_scenario(self, scenario_id: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a specific scenario (synchronous - for backward compatibility)
        
        Args:
            scenario_id: ID of scenario to run
            params: Scenario-specific parameters
            
        Returns:
            Scenario results
        """
        pass
    
    # === NEW: Enhanced Scenario Execution ===
    
    def get_scenario_execution_mode(self, scenario_id: str) -> ExecutionMode:
        """
        Get execution mode for a specific scenario
        
        Args:
            scenario_id: Scenario identifier
            
        Returns:
            Execution mode (default: SYNCHRONOUS)
        """
        return ExecutionMode.SYNCHRONOUS
    
    def start_scenario(self, scenario_id: str, params: Dict[str, Any]) -> str:
        """
        Start scenario execution (async support)
        
        Args:
            scenario_id: ID of scenario to run
            params: Scenario-specific parameters
            
        Returns:
            Execution ID for tracking progress
        """
        # Default: run synchronously and return fake execution_id
        import uuid
        execution_id = str(uuid.uuid4())
        results = self.run_scenario(scenario_id, params)
        self._store_execution(execution_id, scenario_id, results, ExecutionStatus.COMPLETED)
        return execution_id
    
    def get_execution_progress(self, execution_id: str) -> Dict[str, Any]:
        """
        Get current progress of scenario execution
        
        Args:
            execution_id: Execution identifier
            
        Returns:
            Progress information (status, percentage, current_step, etc.)
        """
        # Default implementation - modules can override
        execution = self._load_execution(execution_id)
        if not execution:
            return {'status': ExecutionStatus.FAILED.value, 'error': 'Execution not found'}
        return {
            'execution_id': execution_id,
            'status': execution.get('status', ExecutionStatus.COMPLETED.value),
            'progress_percent': 100 if execution.get('status') == ExecutionStatus.COMPLETED.value else 0
        }
    
    def get_execution_results(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        Get final results of scenario execution (blocks if still running)
        
        Args:
            execution_id: Execution identifier
            
        Returns:
            Scenario results or None if not found
        """
        execution = self._load_execution(execution_id)
        return execution.get('results') if execution else None
    
    def cancel_execution(self, execution_id: str) -> bool:
        """
        Cancel a running scenario execution
        
        Args:
            execution_id: Execution identifier
            
        Returns:
            True if cancelled successfully
        """
        # Default implementation - modules can override
        execution = self._load_execution(execution_id)
        if execution and execution.get('status') == ExecutionStatus.RUNNING.value:
            execution['status'] = ExecutionStatus.CANCELLED.value
            self._save_execution(execution_id, execution)
            return True
        return False
    
    # === NEW: Service Orchestration ===
    
    def get_services(self) -> List[ServiceDefinition]:
        """
        Get Docker services this module needs
        
        Returns:
            List of service definitions (empty by default)
        """
        return []
    
    def get_service_endpoints(self) -> Dict[str, str]:
        """
        Get URLs/endpoints for this module's deployed services
        
        Returns:
            Dictionary of service_name -> endpoint URL
        """
        return {}
    
    # === NEW: Configuration Schema ===
    
    @classmethod
    def get_config_schema(cls) -> Optional[Type[BaseModel]]:
        """
        Get Pydantic model for module configuration validation
        
        Returns:
            Pydantic model class or None for no validation
        """
        return None
    
    # === NEW: Retrofit Support ===
    
    def can_retrofit(self, simulation_data: Dict[str, Any]) -> tuple[bool, str]:
        """
        Check if module can be added to existing simulation
        
        Args:
            simulation_data: Current simulation data
            
        Returns:
            Tuple of (can_retrofit, reason_if_not)
        """
        # Default: check if required components exist
        required = self.get_required_components()
        if not required:
            return True, ""
        
        tech_stack = simulation_data.get('tech_stack', [])
        tech_categories = {component.get('category') for component in tech_stack}
        
        missing = [comp for comp in required if comp not in tech_categories]
        if missing:
            return False, f"Missing required components: {', '.join(missing)}"
        
        return True, ""
    
    def retrofit(self, simulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add module to existing simulation (generate necessary data)
        
        Args:
            simulation_data: Current simulation data
            
        Returns:
            Updated simulation data with module additions
        """
        # Default: just call extend_simulation_data
        return self.extend_simulation_data(simulation_data)
    
    # === Helper Methods for Execution Storage ===
    
    def _store_execution(self, execution_id: str, scenario_id: str, results: Dict[str, Any], status: ExecutionStatus):
        """Store execution results"""
        import json
        from datetime import datetime
        
        # Load current simulation data
        self._load_simulation_data()
        
        # Initialize executions structure
        if 'metadata' not in self.simulation_data:
            self.simulation_data['metadata'] = {}
        if 'modules' not in self.simulation_data['metadata']:
            self.simulation_data['metadata']['modules'] = {}
        if 'executions' not in self.simulation_data['metadata']['modules']:
            self.simulation_data['metadata']['modules']['executions'] = {}
        if self.module_id not in self.simulation_data['metadata']['modules']['executions']:
            self.simulation_data['metadata']['modules']['executions'][self.module_id] = []
        
        # Add execution
        execution = {
            'execution_id': execution_id,
            'scenario_id': scenario_id,
            'status': status.value,
            'started_at': datetime.utcnow().isoformat() + 'Z',
            'completed_at': datetime.utcnow().isoformat() + 'Z' if status == ExecutionStatus.COMPLETED else None,
            'results': results
        }
        
        self.simulation_data['metadata']['modules']['executions'][self.module_id].append(execution)
        
        # Save
        config_file = self.simulation_path / "simulation.json"
        with open(config_file, 'w') as f:
            json.dump(self.simulation_data, f, indent=2)
    
    def _load_execution(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Load execution by ID"""
        self._load_simulation_data()
        executions = (self.simulation_data.get('metadata', {})
                     .get('modules', {})
                     .get('executions', {})
                     .get(self.module_id, []))
        
        for execution in executions:
            if execution.get('execution_id') == execution_id:
                return execution
        return None
    
    def _save_execution(self, execution_id: str, execution: Dict[str, Any]):
        """Update existing execution"""
        import json
        self._load_simulation_data()
        
        executions = (self.simulation_data.get('metadata', {})
                     .get('modules', {})
                     .get('executions', {})
                     .get(self.module_id, []))
        
        for i, ex in enumerate(executions):
            if ex.get('execution_id') == execution_id:
                executions[i] = execution
                break
        
        config_file = self.simulation_path / "simulation.json"
        with open(config_file, 'w') as f:
            json.dump(self.simulation_data, f, indent=2)
    
    # === Existing Methods (for backward compatibility) ===
    
    def get_api_endpoints(self) -> List[Dict[str, Any]]:
        """
        Return custom API endpoints for this module
        
        Returns:
            List of endpoint definitions
        """
        return []
    
    def get_ui_components(self) -> List[Dict[str, Any]]:
        """
        Return UI component definitions for this module
        
        Returns:
            List of UI component specs
        """
        return []
    
    def validate_configuration(self) -> tuple[bool, Optional[str]]:
        """
        Validate module configuration
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        return True, None
    
    def on_simulation_start(self):
        """Called when simulation is started"""
        pass
    
    def on_simulation_stop(self):
        """Called when simulation is stopped"""
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current module status
        
        Returns:
            Status dictionary
        """
        return {
            'module_id': self.module_id,
            'enabled': self.enabled,
            'configured': self.validate_configuration()[0]
        }
