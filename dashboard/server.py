"""
Web Dashboard Server for Organization Simulator
Provides REST API and WebSocket endpoints for managing simulations
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import asyncio
import json
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from simulator.orchestrator import SimulationOrchestrator
from simulator.runtime import SimulationRuntime
from simulator.monitor import SimulationMonitor
from simulator.core.config import Config
from agents.test.integration_agent import IntegrationAgent
from agents.test.performance_agent import PerformanceAgent
from datetime import datetime, timedelta

# Simple cache for simulation list
_simulation_cache = {"data": None, "timestamp": None}
CACHE_DURATION = timedelta(seconds=30)  # Cache for 30 seconds

# Cache for Docker stats (expensive to fetch)
_stats_cache = {}
_stats_cache_lock = None  # Will be initialized in startup event
STATS_CACHE_DURATION = timedelta(seconds=10)  # Cache stats for 10 seconds

def clear_simulation_cache():
    """Clear the simulation cache"""
    global _simulation_cache
    _simulation_cache = {"data": None, "timestamp": None}

app = FastAPI(title="Organization Simulator Dashboard", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = SimulationOrchestrator()
runtime = SimulationRuntime()
monitor = SimulationMonitor()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# Background task for updating stats cache
async def update_stats_cache():
    """Periodically update stats cache for running simulations"""
    while True:
        try:
            await asyncio.sleep(10)  # Update every 10 seconds
            
            # Get list of running simulations
            sim_dir = Config.SIMULATIONS_DIR
            if not sim_dir.exists():
                continue
                
            for simulation_dir in sim_dir.iterdir():
                if not simulation_dir.is_dir():
                    continue
                    
                sim_name = simulation_dir.name
                
                # Check if running by reading state file (fast)
                try:
                    state_file = Path(f".simulator/state/{sim_name}.json")
                    if state_file.exists():
                        with open(state_file) as f:
                            state_data = json.load(f)
                            status = state_data.get("status", "stopped")
                    else:
                        status = "stopped"
                    
                    if status == 'running':
                        # Fetch stats in background (in thread to avoid blocking)
                        try:
                            stats = await asyncio.to_thread(monitor.get_simulation_stats, sim_name)
                            async with _stats_cache_lock:
                                _stats_cache[sim_name] = {
                                    'data': stats,
                                    'timestamp': datetime.now()
                                }
                        except Exception as e:
                            print(f"Error fetching stats for {sim_name}: {e}")
                    else:
                        # Remove from cache if stopped
                        async with _stats_cache_lock:
                            _stats_cache.pop(sim_name, None)
                except:
                    pass
        except Exception as e:
            print(f"Error in stats cache update task: {e}")

@app.on_event("startup")
async def startup_event():
    """Start background tasks"""
    global _stats_cache_lock
    _stats_cache_lock = asyncio.Lock()
    
    # Ensure orchestrator is fully initialized
    modules_dir = Path(__file__).parent.parent / 'simulator' / 'modules'
    if modules_dir.exists():
        orchestrator.module_registry.discover_modules(modules_dir)
    
    asyncio.create_task(update_stats_cache())


# Pydantic models
class SimulationCreate(BaseModel):
    name: str
    template: str = "saas-startup"
    modules: Optional[Dict[str, Dict[str, Any]]] = None

class SimulationClone(BaseModel):
    source_name: str
    new_name: str
    scale: float = 1.0

class TestConfig(BaseModel):
    simulation_name: str
    concurrent_users: int = 10
    duration: int = 30

class ModuleEnable(BaseModel):
    module_id: str
    config: Dict[str, Any]

class ScenarioRun(BaseModel):
    scenario_id: str
    params: Dict[str, Any] = {}


# API Endpoints
@app.get("/")
async def root():
    return {"message": "Organization Simulator Dashboard API", "version": "1.0.0"}


@app.get("/api/simulations")
async def list_simulations(include_stats: bool = False):
    """Get all simulations with their status (cached for 2 seconds)
    
    Args:
        include_stats: If True, includes detailed stats (slower). Default False.
    """
    global _simulation_cache
    
    # For stats requests, don't use cache (they need fresh data)
    if not include_stats:
        # Check cache only for non-stats requests
        now = datetime.now()
        if (_simulation_cache["data"] is not None and 
            _simulation_cache["timestamp"] is not None and
            now - _simulation_cache["timestamp"] < CACHE_DURATION):
            return _simulation_cache["data"]
    else:
        now = datetime.now()
    
    simulations = []
    sim_dir = Path("simulations")
    
    if not sim_dir.exists():
        result = {"simulations": []}
        if not include_stats:
            _simulation_cache = {"data": result, "timestamp": now}
        return result
    
    for sim_path in sim_dir.iterdir():
        if sim_path.is_dir() and not sim_path.name.startswith('.'):
            config_path = sim_path / "simulation.json"
            if config_path.exists():
                try:
                    with open(config_path) as f:
                        config = json.load(f)
                    
                    # Read state from file instead of making Docker API calls
                    status = "stopped"
                    stats = None
                    
                    try:
                        state_file = Path(f".simulator/state/{sim_path.name}.json")
                        if state_file.exists():
                            with open(state_file) as f:
                                state_data = json.load(f)
                                status = state_data.get("status", "stopped")
                        
                        # Only get full stats if explicitly requested AND running
                        if include_stats and status == "running":
                            stats = monitor.get_simulation_stats(sim_path.name)
                            
                            # Normalize stats format for frontend
                            if 'totals' in stats:
                                totals = stats['totals']
                                stats['total_cpu'] = totals.get('cpu_percent', 0)
                                stats['total_memory'] = totals.get('memory_mb', 0) * 1024 * 1024
                                stats['total_network_rx'] = totals.get('network_rx_mb', 0) * 1024 * 1024
                                stats['total_network_tx'] = totals.get('network_tx_mb', 0) * 1024 * 1024
                    except:
                        status = "stopped"
                    
                    # Get employee count from organization if available
                    org = config.get("organization", {})
                    employee_count = org.get("employee_count", 0) if isinstance(org, dict) else 0
                    
                    simulations.append({
                        "name": sim_path.name,
                        "template": config.get("template", "unknown"),
                        "status": status,
                        "created": config.get("created", config.get("created_at", "unknown")),
                        "size": config.get("size", "unknown"),
                        "industry": config.get("industry", "unknown"),
                        "employee_count": employee_count,
                        "stats": stats
                    })
                except Exception as e:
                    # Skip invalid simulations
                    continue
    
    result = {"simulations": simulations}
    if not include_stats:
        _simulation_cache = {"data": result, "timestamp": now}
    return result


@app.get("/api/simulations/{name}/details")
async def get_simulation_details(name: str):
    """Get complete simulation details including org structure, tech stack, etc."""
    
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    config_file = sim_dir / "simulation.json"
    if not config_file.exists():
        raise HTTPException(status_code=404, detail=f"Simulation config not found for '{name}'")
    
    try:
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Read status from state file (fast, no Pydantic validation)
        status = 'stopped'
        try:
            state_file = Path(f".simulator/state/{name}.json")
            if state_file.exists():
                with open(state_file) as f:
                    state_data = json.load(f)
                    status = state_data.get("status", "stopped")
        except:
            status = 'stopped'
        
        # Get stats from cache if available
        stats = None
        if status == 'running':
            async with _stats_cache_lock:
                cached = _stats_cache.get(name)
                if cached:
                    # Check if cache is still valid
                    age = datetime.now() - cached['timestamp']
                    if age < STATS_CACHE_DURATION:
                        stats = cached['data']
        
        result = {
            "name": name,
            "status": status,
            "template": data.get("template", "unknown"),
            "size": data.get("size", "unknown"),
            "industry": data.get("industry", "unknown"),
            "created_at": data.get("created_at", data.get("created", "unknown")),
            "organization": data.get("organization", {}),
            "tech_stack": data.get("tech_stack", {}),
            "business_domains": data.get("business_domains", []),
            "metadata": data.get("metadata", {}),
            "stats": stats
        }
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading simulation: {str(e)}")


@app.get("/api/simulations/{name}")
async def get_simulation(name: str):
    """Get detailed simulation information"""
    config_path = Path(f"simulations/{name}/simulation.json")
    
    if not config_path.exists():
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    with open(config_path) as f:
        config = json.load(f)
    
    # Get status from state file (fast, no Docker calls)
    status = 'stopped'
    stats = None
    try:
        state_file = Path(f".simulator/state/{name}.json")
        if state_file.exists():
            with open(state_file) as f:
                state_data = json.load(f)
                status = state_data.get("status", "stopped")
        
        # Only get stats from cache if running
        if status == 'running':
            async with _stats_cache_lock:
                cached = _stats_cache.get(name)
                if cached:
                    age = datetime.now() - cached['timestamp']
                    if age < STATS_CACHE_DURATION:
                        stats = cached['data']
    except:
        status = 'stopped'
    
    return {
        "name": name,
        "status": status,
        "config": config,
        "stats": stats
    }


@app.post("/api/simulations")
async def create_simulation(sim: SimulationCreate):
    """Create a new simulation"""
    try:
        result = orchestrator.create_simulation(
            name=sim.name,
            template=sim.template,
            modules=sim.modules
        )
        clear_simulation_cache()
        await manager.broadcast({
            "type": "simulation_created",
            "name": sim.name,
            "template": sim.template
        })
        return {"success": True, "message": f"Simulation '{sim.name}' created"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/simulations/{name}/start")
async def start_simulation(name: str):
    """Start a simulation"""
    try:
        runtime.start_simulation(name)
        clear_simulation_cache()
        await manager.broadcast({
            "type": "simulation_started",
            "name": name
        })
        return {"success": True, "message": f"Simulation '{name}' started"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/simulations/{name}/stop")
async def stop_simulation(name: str):
    """Stop a simulation"""
    try:
        runtime.stop_simulation(name)
        clear_simulation_cache()
        await manager.broadcast({
            "type": "simulation_stopped",
            "name": name
        })
        return {"success": True, "message": f"Simulation '{name}' stopped"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/simulations/{name}")
async def delete_simulation(name: str):
    """Delete a simulation"""
    try:
        runtime.delete_simulation(name)
        clear_simulation_cache()
        await manager.broadcast({
            "type": "simulation_deleted",
            "name": name
        })
        return {"success": True, "message": f"Simulation '{name}' deleted"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/simulations/clone")
async def clone_simulation(clone: SimulationClone):
    """Clone a simulation"""
    try:
        orchestrator.clone_simulation(
            source_name=clone.source_name,
            new_name=clone.new_name,
            scale=clone.scale
        )
        clear_simulation_cache()
        await manager.broadcast({
            "type": "simulation_cloned",
            "source": clone.source_name,
            "new_name": clone.new_name,
            "scale": clone.scale
        })
        return {"success": True, "message": f"Simulation cloned to '{clone.new_name}'"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/simulations/{name}/export")
async def export_simulation(name: str):
    """Export a simulation"""
    try:
        output_path = orchestrator.export_simulation(name)
        return {"success": True, "path": str(output_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/simulations/{name}/stats")
async def get_simulation_stats(name: str):
    """Get real-time simulation statistics"""
    try:
        stats = monitor.get_simulation_stats(name)
        return stats
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/simulations/{name}/test/integration")
async def run_integration_tests(name: str):
    """Run integration tests"""
    try:
        agent = IntegrationAgent()
        
        # Get simulation config for API URL
        config_path = Path(f"simulations/{name}/simulation.json")
        if config_path.exists():
            with open(config_path) as f:
                sim_config = json.load(f)
        else:
            sim_config = {}
        
        # Run tests with API URL
        report = agent.run_tests(
            simulation_name=name,
            config={'api_url': 'http://localhost:8000'}
        )
        
        # Calculate pass/fail - check both 'passed' and 'status' fields
        tests = report.get('tests', [])
        passed = all(
            t.get('passed', False) or t.get('status') == 'passed' 
            for t in tests
        )
        
        return {
            "success": True,
            "report": report,
            "passed": passed
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/simulations/{name}/test/performance")
async def run_performance_tests(name: str, config: TestConfig):
    """Run performance tests"""
    try:
        agent = PerformanceAgent()
        
        # Run tests with configuration
        report = agent.run_tests(
            simulation_name=name,
            config={
                'api_url': 'http://localhost:8000',
                'duration': config.duration,
                'concurrent_users': config.concurrent_users
            }
        )
        
        # Calculate pass/fail - check both 'passed' and 'status' fields
        tests = report.get('tests', [])
        passed = all(
            t.get('passed', False) or t.get('status') == 'passed'
            for t in tests
        )
        
        return {
            "success": True,
            "report": report,
            "passed": passed
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/model-options")
async def get_model_options():
    """Get available organization sizes and industries from models"""
    from simulator.core.models import OrganizationSize, Industry
    
    return {
        "sizes": [
            {"value": size.value, "label": size.value.title(), "description": get_size_description(size)}
            for size in OrganizationSize
        ],
        "industries": [
            {"value": industry.value, "label": industry.value.title()}
            for industry in Industry
        ],
        "architectures": [
            {"value": "monolith", "label": "Monolith"},
            {"value": "monolith-to-microservices", "label": "Monolith to Microservices"},
            {"value": "microservices", "label": "Microservices"},
            {"value": "hybrid", "label": "Hybrid"}
        ],
        "cloud_providers": [
            {"value": "AWS", "label": "Amazon Web Services (AWS)"},
            {"value": "Azure", "label": "Microsoft Azure"},
            {"value": "GCP", "label": "Google Cloud Platform (GCP)"},
            {"value": "multi-cloud", "label": "Multi-Cloud"}
        ]
    }


def get_size_description(size):
    """Get employee range description for organization size"""
    descriptions = {
        "small": "10-50 employees",
        "medium": "50-500 employees",
        "large": "500-5,000 employees",
        "enterprise": "5,000+ employees"
    }
    return descriptions.get(size.value, "")


@app.post("/api/templates")
async def create_template(request: dict):
    """Create a new custom template"""
    import yaml
    
    # Validate required fields
    required_fields = ['name', 'size', 'industry', 'employee_count']
    for field in required_fields:
        if field not in request:
            raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
    
    template_name = request['name'].lower().replace(' ', '-')
    template_dir = Path("templates") / template_name
    
    # Check if template already exists
    if template_dir.exists():
        raise HTTPException(status_code=400, detail=f"Template '{template_name}' already exists")
    
    # Create template directory
    template_dir.mkdir(parents=True, exist_ok=True)
    
    # Create config.yaml
    config = {
        'description': request['name'],
        'size': request['size'],
        'industry': request['industry'],
        'employee_count': request['employee_count'],
        'architecture': request.get('architecture', 'microservices'),
        'cloud_provider': request.get('cloud_provider', 'AWS'),
        'metadata': {
            'created_at': datetime.now().isoformat(),
            'custom': True
        }
    }
    
    config_file = template_dir / "config.yaml"
    with open(config_file, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    # Create README.md
    readme_content = f"""# {request['name']} Template

**Size**: {request['size'].title()}  
**Industry**: {request['industry'].title()}  
**Employee Count**: {request['employee_count']}  
**Architecture**: {request.get('architecture', 'microservices').title()}  
**Cloud Provider**: {request.get('cloud_provider', 'AWS')}

This is a custom template created via the dashboard.

## Usage

```bash
./sim create my-simulation --template {template_name}
```
"""
    
    readme_file = template_dir / "README.md"
    with open(readme_file, 'w') as f:
        f.write(readme_content)
    
    return {
        "success": True,
        "template_id": template_name,
        "message": f"Template '{request['name']}' created successfully"
    }


@app.get("/api/templates")
async def list_templates():
    """Get available simulation templates from the templates directory"""
    templates = []
    templates_dir = Path("templates")
    
    if templates_dir.exists():
        for template_path in templates_dir.iterdir():
            if template_path.is_dir() and not template_path.name.startswith('.'):
                config_path = template_path / "config.yaml"
                if config_path.exists():
                    try:
                        import yaml
                        with open(config_path) as f:
                            config = yaml.safe_load(f)
                        
                        templates.append({
                            "id": template_path.name,
                            "name": config.get('description', template_path.name).title(),
                            "description": config.get('description', 'No description available'),
                            "size": config.get('size', 'medium'),
                            "employees": config.get('employee_count', 100)
                        })
                    except Exception as e:
                        # Skip invalid templates
                        print(f"Warning: Could not load template {template_path.name}: {e}")
                        continue
    
    return {"templates": templates}


# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Only send stats for running simulations (lightweight)
            simulations_with_stats = []
            sim_dir = Path("simulations")
            
            if sim_dir.exists():
                for sim_path in sim_dir.iterdir():
                    if sim_path.is_dir() and not sim_path.name.startswith('.'):
                        # Quick check if running
                        try:
                            containers = monitor.client.containers.list(
                                filters={'network': f'{sim_path.name}-network'}
                            )
                            if len(containers) > 0:
                                # Only fetch stats for running simulations
                                stats = monitor.get_simulation_stats(sim_path.name)
                                
                                # Normalize stats
                                if stats and 'totals' in stats:
                                    totals = stats['totals']
                                    stats['total_cpu'] = totals.get('cpu_percent', 0)
                                    stats['total_memory'] = totals.get('memory_mb', 0) * 1024 * 1024
                                    stats['total_network_rx'] = totals.get('network_rx_mb', 0) * 1024 * 1024
                                    stats['total_network_tx'] = totals.get('network_tx_mb', 0) * 1024 * 1024
                                
                                simulations_with_stats.append({
                                    "name": sim_path.name,
                                    "status": "running",
                                    "stats": stats
                                })
                        except:
                            pass
            
            await websocket.send_json({
                "type": "stats_update",
                "simulations": simulations_with_stats
            })
            
            await asyncio.sleep(5)
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ============================================================================
# MODULE API ENDPOINTS
# ============================================================================

@app.get("/api/modules")
async def list_modules():
    """List all available modules"""
    try:
        modules = orchestrator.module_registry.get_all_modules()
        result = []
        
        for module_id, module_class in modules.items():
            # Create temporary instance to get info
            temp_instance = module_class(Path('.'), {})
            result.append({
                'id': temp_instance.module_id,
                'name': temp_instance.module_name,
                'version': temp_instance.module_version,
                'description': temp_instance.description,
                'scenarios': len(temp_instance.get_available_scenarios())
            })
        
        return {'modules': result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/modules/{module_id}")
async def get_module_details(module_id: str):
    """Get detailed information about a specific module"""
    try:
        module_class = orchestrator.module_registry.get_module(module_id)
        if not module_class:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found")
        
        # Create temporary instance
        temp_instance = module_class(Path('.'), {})
        
        return {
            'id': temp_instance.module_id,
            'name': temp_instance.module_name,
            'version': temp_instance.module_version,
            'description': temp_instance.description,
            'required_components': temp_instance.get_required_components(),
            'scenarios': temp_instance.get_available_scenarios()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/simulations/{name}/modules")
async def get_simulation_modules(name: str):
    """Get modules enabled for a simulation"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    config_file = sim_dir / "simulation.json"
    if not config_file.exists():
        raise HTTPException(status_code=404, detail=f"Simulation config not found")
    
    try:
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        modules = data.get('metadata', {}).get('modules', {})
        return {
            'simulation': name,
            'modules': modules
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/simulations/{name}/security")
async def get_security_status(name: str):
    """Get security module status for a simulation"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    config_file = sim_dir / "simulation.json"
    if not config_file.exists():
        raise HTTPException(status_code=404, detail=f"Simulation config not found")
    
    try:
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Try to get security data from metadata.modules.data.security
        security_data = data.get('metadata', {}).get('modules', {}).get('data', {}).get('security', {})
        
        if not security_data:
            raise HTTPException(status_code=404, detail="Security module not enabled")
        
        return {
            'simulation': name,
            'security': security_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/simulations/{name}/security/config")
async def update_security_config(name: str, config_update: Dict[str, Any]):
    """Update security module configuration"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    config_file = sim_dir / "simulation.json"
    if not config_file.exists():
        raise HTTPException(status_code=404, detail=f"Simulation config not found")
    
    try:
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Navigate to security config
        if 'metadata' not in data:
            data['metadata'] = {}
        if 'modules' not in data['metadata']:
            data['metadata']['modules'] = {}
        if 'data' not in data['metadata']['modules']:
            data['metadata']['modules']['data'] = {}
        if 'security' not in data['metadata']['modules']['data']:
            raise HTTPException(status_code=404, detail="Security module not enabled")
        
        # Update the config
        security_config = data['metadata']['modules']['data']['security']
        
        # Deep merge the config_update
        for key, value in config_update.items():
            if isinstance(value, dict) and key in security_config and isinstance(security_config[key], dict):
                security_config[key].update(value)
            else:
                security_config[key] = value
        
        # Save updated config
        with open(config_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        # Clear simulation cache
        clear_simulation_cache()
        
        return {
            'success': True,
            'message': 'Security configuration updated',
            'config': security_config
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/simulations/{name}/security/scenarios")
async def list_security_scenarios(name: str):
    """List available security scenarios for a simulation"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        from simulator.modules.security import SecurityModule
        
        # Load config
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Get security config from metadata
        security_config = data.get('metadata', {}).get('modules', {}).get('data', {}).get('security', {})
        
        if not security_config:
            raise HTTPException(status_code=404, detail="Security module not enabled")
        
        # Create module instance
        module = SecurityModule(sim_dir, security_config)
        scenarios = module.get_available_scenarios()
        
        return {
            'simulation': name,
            'scenarios': scenarios
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/simulations/{name}/security/scenarios/{scenario_id}/run")
async def run_security_scenario(name: str, scenario_id: str, params: ScenarioRun):
    """Run a security scenario"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        from simulator.modules.security import SecurityModule
        
        # Load config
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Get security config
        modules_metadata = data.get('metadata', {}).get('modules', {})
        security_config = modules_metadata.get('data', {}).get('security', {})
        
        if not security_config:
            # Try alternative location (for modules created directly)
            security_config = data.get('security', {})
        
        if not security_config:
            raise HTTPException(status_code=404, detail="Security module not enabled")
        
        # Create module instance
        module = SecurityModule(sim_dir, security_config)
        
        # Run scenario
        results = module.run_scenario(scenario_id, params.params)
        
        return {
            'success': True,
            'simulation': name,
            'scenario': scenario_id,
            'results': results
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# === NEW: Generic Module API Endpoints ===

@app.post("/api/simulations/{name}/modules/{module_id}/scenarios/{scenario_id}/execute")
async def execute_module_scenario(name: str, module_id: str, scenario_id: str, params: ScenarioRun):
    """
    Execute a module scenario (supports async execution)
    Returns execution_id for tracking progress
    """
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        # Get module class
        module_class = orchestrator.module_registry.get_module(module_id)
        if not module_class:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found")
        
        # Load simulation data
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Get module config
        module_config = data.get('metadata', {}).get('modules', {}).get('config', {}).get(module_id, {})
        
        # Create module instance
        module = module_class(sim_dir, module_config)
        
        # Start scenario (async)
        execution_id = module.start_scenario(scenario_id, params.params)
        
        return {
            'success': True,
            'simulation': name,
            'module_id': module_id,
            'scenario_id': scenario_id,
            'execution_id': execution_id,
            'execution_mode': module.get_scenario_execution_mode(scenario_id).value
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/simulations/{name}/modules/{module_id}/executions/{execution_id}")
async def get_execution_status(name: str, module_id: str, execution_id: str):
    """Get status and progress of scenario execution"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        # Get module class
        module_class = orchestrator.module_registry.get_module(module_id)
        if not module_class:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found")
        
        # Load simulation data
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Get module config
        module_config = data.get('metadata', {}).get('modules', {}).get('config', {}).get(module_id, {})
        
        # Create module instance
        module = module_class(sim_dir, module_config)
        
        # Get progress
        progress = module.get_execution_progress(execution_id)
        
        return {
            'success': True,
            'simulation': name,
            'module_id': module_id,
            'execution_id': execution_id,
            'progress': progress
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/simulations/{name}/modules/{module_id}/executions/{execution_id}/results")
async def get_execution_results(name: str, module_id: str, execution_id: str):
    """Get final results of scenario execution"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        # Get module class
        module_class = orchestrator.module_registry.get_module(module_id)
        if not module_class:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found")
        
        # Load simulation data
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Get module config
        module_config = data.get('metadata', {}).get('modules', {}).get('config', {}).get(module_id, {})
        
        # Create module instance
        module = module_class(sim_dir, module_config)
        
        # Get results
        results = module.get_execution_results(execution_id)
        
        if results is None:
            raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found")
        
        return {
            'success': True,
            'simulation': name,
            'module_id': module_id,
            'execution_id': execution_id,
            'results': results
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/simulations/{name}/modules/{module_id}/executions/{execution_id}")
async def cancel_execution(name: str, module_id: str, execution_id: str):
    """Cancel a running scenario execution"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        # Get module class
        module_class = orchestrator.module_registry.get_module(module_id)
        if not module_class:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found")
        
        # Load simulation data
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Get module config
        module_config = data.get('metadata', {}).get('modules', {}).get('config', {}).get(module_id, {})
        
        # Create module instance
        module = module_class(sim_dir, module_config)
        
        # Cancel execution
        cancelled = module.cancel_execution(execution_id)
        
        return {
            'success': cancelled,
            'simulation': name,
            'module_id': module_id,
            'execution_id': execution_id,
            'cancelled': cancelled
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/simulations/{name}/modules/{module_id}/services")
async def get_module_services(name: str, module_id: str):
    """Get Docker services required by a module"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        # Get module class
        module_class = orchestrator.module_registry.get_module(module_id)
        if not module_class:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found")
        
        # Load simulation data
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Get module config
        module_config = data.get('metadata', {}).get('modules', {}).get('config', {}).get(module_id, {})
        
        # Create module instance
        module = module_class(sim_dir, module_config)
        
        # Get services
        services = module.get_services()
        endpoints = module.get_service_endpoints()
        
        return {
            'success': True,
            'simulation': name,
            'module_id': module_id,
            'services': [
                {
                    'name': svc.name,
                    'image': svc.image,
                    'ports': svc.ports,
                    'networks': svc.networks,
                    'depends_on': svc.depends_on
                }
                for svc in services
            ],
            'endpoints': endpoints
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/simulations/{name}/modules/{module_id}/retrofit")
async def retrofit_module(name: str, module_id: str):
    """Add module to existing simulation"""
    sim_dir = Config.get_simulation_dir(name)
    if not sim_dir.exists():
        raise HTTPException(status_code=404, detail=f"Simulation '{name}' not found")
    
    try:
        # Get module class
        module_class = orchestrator.module_registry.get_module(module_id)
        if not module_class:
            raise HTTPException(status_code=404, detail=f"Module '{module_id}' not found")
        
        # Load simulation data
        config_file = sim_dir / "simulation.json"
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Check if module already exists
        existing_modules = data.get('metadata', {}).get('modules', {}).get('config', {})
        if module_id in existing_modules:
            raise HTTPException(status_code=400, detail=f"Module '{module_id}' already exists in simulation")
        
        # Create temporary module instance with empty config
        module = module_class(sim_dir, {})
        
        # Check if retrofit is possible
        can_retrofit, reason = module.can_retrofit(data)
        if not can_retrofit:
            raise HTTPException(status_code=400, detail=f"Cannot retrofit module: {reason}")
        
        # Perform retrofit
        updated_data = module.retrofit(data)
        
        # Add module to config
        if 'metadata' not in updated_data:
            updated_data['metadata'] = {}
        if 'modules' not in updated_data['metadata']:
            updated_data['metadata']['modules'] = {}
        if 'config' not in updated_data['metadata']['modules']:
            updated_data['metadata']['modules']['config'] = {}
        
        updated_data['metadata']['modules']['config'][module_id] = {'enabled': True}
        
        # Save updated simulation
        with open(config_file, 'w') as f:
            json.dump(updated_data, f, indent=2)
        
        return {
            'success': True,
            'simulation': name,
            'module_id': module_id,
            'message': f"Module '{module_id}' successfully added to simulation"
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/simulations/{name}/services/start")
async def start_simulation_services(name: str, module_id: Optional[str] = None):
    """Start Docker services for a simulation's modules"""
    try:
        result = orchestrator.start_module_services(name, module_id)
        
        if not result.get('success'):
            raise HTTPException(
                status_code=500,
                detail=result.get('error', 'Failed to start services')
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/simulations/{name}/services/stop")
async def stop_simulation_services(name: str, remove_volumes: bool = False):
    """Stop Docker services for a simulation"""
    try:
        result = orchestrator.stop_module_services(name, remove_volumes)
        
        if not result.get('success'):
            raise HTTPException(
                status_code=500,
                detail=result.get('error', 'Failed to stop services')
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/simulations/{name}/services/status")
async def get_simulation_services_status(name: str):
    """Get status of running services for a simulation"""
    try:
        result = orchestrator.get_module_services_status(name)
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
