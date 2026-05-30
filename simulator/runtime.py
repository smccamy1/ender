"""
Simulation Runtime - Manages lifecycle of simulation environments
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import json
import subprocess
import time
from datetime import datetime

from simulator.core.models import SimulationConfig, SimulationStatus, SimulationState
from simulator.core.config import Config


class SimulationRuntime:
    """Manages running simulations"""
    
    def __init__(self):
        Config.ensure_directories()
        self.state_dir = Config.SIMULATIONS_DIR / ".state"
        self.state_dir.mkdir(exist_ok=True)
    
    def start_simulation(self, name: str, detached: bool = True):
        """Start a simulation environment"""
        sim_path = Config.get_simulation_dir(name)
        if not sim_path.exists():
            raise ValueError(f"Simulation '{name}' does not exist")
        
        # Load simulation config
        config = self._load_simulation_config(sim_path)
        
        # Update state
        state = self._get_or_create_state(name, config)
        state.status = SimulationStatus.STARTING
        self._save_state(state)
        
        # Start docker compose
        compose_file = sim_path / "docker-compose.yml"
        if not compose_file.exists():
            raise ValueError(f"docker-compose.yml not found in {sim_path}")
        
        # Check if docker is available
        docker_check = subprocess.run(["which", "docker"], capture_output=True)
        if docker_check.returncode != 0:
            state.status = SimulationStatus.ERROR
            state.error_message = "Docker is not installed or not in PATH"
            self._save_state(state)
            raise RuntimeError(
                "Docker is not installed.\n\n"
                "To install Docker Desktop:\n"
                "  macOS: https://docs.docker.com/desktop/install/mac-install/\n"
                "  Linux: https://docs.docker.com/engine/install/\n"
                "  Windows: https://docs.docker.com/desktop/install/windows-install/\n\n"
                "After installation, restart your terminal and try again."
            )
        
        try:
            # Try docker compose (new) first, then docker-compose (old)
            cmd = ["docker", "compose", "-f", str(compose_file), "up"]
            if detached:
                cmd.append("-d")
            
            result = subprocess.run(
                cmd,
                cwd=sim_path,
                capture_output=True,
                text=True
            )
            
            # If new docker compose command failed, try old docker-compose
            if result.returncode != 0 and "unknown command" in result.stderr.lower():
                cmd = ["docker-compose", "-f", str(compose_file), "up"]
                if detached:
                    cmd.append("-d")
                
                result = subprocess.run(
                    cmd,
                    cwd=sim_path,
                    capture_output=True,
                    text=True
                )
            
            if result.returncode != 0:
                state.status = SimulationStatus.ERROR
                state.error_message = result.stderr
                self._save_state(state)
                raise RuntimeError(f"Failed to start simulation: {result.stderr}")
            
            # Wait a moment for services to start
            time.sleep(2)
            
            # Get container info
            state.container_ids = self._get_container_ids(sim_path)
            state.urls = self._get_service_urls(config, sim_path)
            state.status = SimulationStatus.RUNNING
            state.started_at = datetime.now()
            self._save_state(state)
            
        except Exception as e:
            state.status = SimulationStatus.ERROR
            state.error_message = str(e)
            self._save_state(state)
            raise
    
    def stop_simulation(self, name: str):
        """Stop a running simulation"""
        sim_path = Config.get_simulation_dir(name)
        if not sim_path.exists():
            raise ValueError(f"Simulation '{name}' does not exist")
        
        state = self._load_state(name)
        if not state:
            raise ValueError(f"No state found for simulation '{name}'")
        
        state.status = SimulationStatus.STOPPING
        self._save_state(state)
        
        # Stop docker compose
        compose_file = sim_path / "docker-compose.yml"
        if compose_file.exists():
            result = subprocess.run(
                ["docker-compose", "-f", str(compose_file), "down"],
                cwd=sim_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                state.status = SimulationStatus.ERROR
                state.error_message = result.stderr
                self._save_state(state)
                raise RuntimeError(f"Failed to stop simulation: {result.stderr}")
        
        state.status = SimulationStatus.STOPPED
        state.stopped_at = datetime.now()
        state.container_ids = {}
        self._save_state(state)
    
    def delete_simulation(self, name: str):
        """Delete a simulation and all its data"""
        # Stop first if running
        try:
            self.stop_simulation(name)
        except:
            pass  # Already stopped or doesn't exist
        
        # Delete simulation directory
        sim_path = Config.get_simulation_dir(name)
        if sim_path.exists():
            import shutil
            shutil.rmtree(sim_path)
        
        # Delete state file
        state_file = self.state_dir / f"{name}.json"
        if state_file.exists():
            state_file.unlink()
    
    def list_simulations(self) -> List[Dict[str, Any]]:
        """List all simulations"""
        simulations = []
        
        for sim_dir in Config.SIMULATIONS_DIR.iterdir():
            if sim_dir.is_dir() and not sim_dir.name.startswith('.'):
                try:
                    config = self._load_simulation_config(sim_dir)
                    state = self._load_state(sim_dir.name)
                    
                    simulations.append({
                        'name': sim_dir.name,
                        'template': config.template,
                        'status': state.status.value if state else 'unknown',
                        'created_at': config.created_at.isoformat() if config.created_at else None
                    })
                except:
                    # Skip invalid simulations
                    continue
        
        return simulations
    
    def get_simulation_info(self, name: str) -> Dict[str, Any]:
        """Get detailed information about a simulation"""
        sim_path = Config.get_simulation_dir(name)
        if not sim_path.exists():
            raise ValueError(f"Simulation '{name}' does not exist")
        
        config = self._load_simulation_config(sim_path)
        state = self._load_state(name)
        
        info = {
            'name': name,
            'template': config.template,
            'status': state.status.value if state else 'unknown',
            'created_at': config.created_at.isoformat() if config.created_at else None,
            'size': config.size.value,
            'industry': config.industry.value,
            'employee_count': config.organization.employee_count,
            'departments': [dept.name for dept in config.organization.departments],
            'tech_stack': {
                comp.category.value: comp.name 
                for comp in config.tech_stack.components
            },
            'urls': state.urls if state else {}
        }
        
        return info
    
    def _load_simulation_config(self, sim_path: Path) -> SimulationConfig:
        """Load simulation configuration"""
        config_file = sim_path / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        return SimulationConfig(**data)
    
    def _get_or_create_state(self, name: str, config: SimulationConfig) -> SimulationState:
        """Get or create simulation state"""
        state = self._load_state(name)
        if state:
            return state
        
        return SimulationState(
            name=name,
            config=config,
            status=SimulationStatus.CREATED
        )
    
    def _load_state(self, name: str) -> Optional[SimulationState]:
        """Load simulation state"""
        state_file = self.state_dir / f"{name}.json"
        if not state_file.exists():
            return None
        
        with open(state_file, 'r') as f:
            data = json.load(f)
        return SimulationState(**data)
    
    def _save_state(self, state: SimulationState):
        """Save simulation state"""
        state_file = self.state_dir / f"{state.name}.json"
        with open(state_file, 'w') as f:
            json.dump(json.loads(state.model_dump_json()), f, indent=2, default=str)
    
    def _get_container_ids(self, sim_path: Path) -> Dict[str, str]:
        """Get container IDs for running services"""
        result = subprocess.run(
            ["docker-compose", "ps", "-q"],
            cwd=sim_path,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            return {}
        
        container_ids = {}
        for line in result.stdout.strip().split('\n'):
            if line:
                # Get container name
                name_result = subprocess.run(
                    ["docker", "inspect", "--format", "{{.Name}}", line.strip()],
                    capture_output=True,
                    text=True
                )
                if name_result.returncode == 0:
                    name = name_result.stdout.strip().lstrip('/')
                    container_ids[name] = line.strip()
        
        return container_ids
    
    def _get_service_urls(self, config: SimulationConfig, sim_path: Path) -> Dict[str, str]:
        """Get service URLs"""
        urls = {}
        
        # Parse docker-compose to find port mappings
        # This is a simplified version - in production, you'd parse the YAML properly
        for component in config.tech_stack.components:
            if component.port:
                service_name = component.name.lower().replace(' ', '-')
                urls[service_name] = f"http://localhost:{component.port}"
        
        return urls
