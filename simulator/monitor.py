"""
Simulation Monitor - Track resource usage and metrics
"""

import docker
from typing import Dict, Any, List
from pathlib import Path
import json


class SimulationMonitor:
    """Monitor simulation resource usage and health"""
    
    def __init__(self):
        # Create client lazily to avoid blocking import/startup when Docker
        # daemon is not available or slow to respond.
        self.client = None

    def _ensure_client(self):
        """Ensure Docker client is available. Returns client or None."""
        if self.client is not None:
            return self.client
        try:
            self.client = docker.from_env()
            return self.client
        except Exception:
            # Leave client as None and handle gracefully in callers
            self.client = None
            return None
    
    def get_simulation_stats(self, simulation_name: str) -> Dict[str, Any]:
        """Get resource statistics for a simulation"""
        try:
            # Get Docker client (may be None if Docker is unavailable)
            client = self._ensure_client()
            if client is None:
                return {
                    'status': 'not_available',
                    'message': 'Docker daemon not available'
                }

            # Get all containers for this simulation
            containers = client.containers.list(
                filters={'network': f'{simulation_name}-network'}
            )
            
            if not containers:
                return {
                    'status': 'not_running',
                    'message': f'No containers found for simulation {simulation_name}'
                }
            
            stats = {
                'simulation': simulation_name,
                'status': 'running',
                'container_count': len(containers),
                'containers': []
            }
            
            for container in containers:
                container_stats = container.stats(stream=False)
                
                # Calculate CPU percentage
                cpu_delta = container_stats['cpu_stats']['cpu_usage']['total_usage'] - \
                           container_stats['precpu_stats']['cpu_usage']['total_usage']
                system_delta = container_stats['cpu_stats']['system_cpu_usage'] - \
                              container_stats['precpu_stats']['system_cpu_usage']
                cpu_percent = 0.0
                if system_delta > 0:
                    cpu_percent = (cpu_delta / system_delta) * 100.0
                
                # Calculate memory usage
                memory_usage = container_stats['memory_stats'].get('usage', 0)
                memory_limit = container_stats['memory_stats'].get('limit', 1)
                memory_percent = (memory_usage / memory_limit) * 100
                
                # Network stats
                networks = container_stats.get('networks', {})
                rx_bytes = sum(net['rx_bytes'] for net in networks.values())
                tx_bytes = sum(net['tx_bytes'] for net in networks.values())
                
                stats['containers'].append({
                    'name': container.name,
                    'image': container.image.tags[0] if container.image.tags else 'unknown',
                    'status': container.status,
                    'cpu_percent': round(cpu_percent, 2),
                    'memory_usage_mb': round(memory_usage / (1024 * 1024), 2),
                    'memory_limit_mb': round(memory_limit / (1024 * 1024), 2),
                    'memory_percent': round(memory_percent, 2),
                    'network_rx_mb': round(rx_bytes / (1024 * 1024), 2),
                    'network_tx_mb': round(tx_bytes / (1024 * 1024), 2)
                })
            
            # Calculate totals
            stats['totals'] = {
                'cpu_percent': round(sum(c['cpu_percent'] for c in stats['containers']), 2),
                'memory_mb': round(sum(c['memory_usage_mb'] for c in stats['containers']), 2),
                'network_rx_mb': round(sum(c['network_rx_mb'] for c in stats['containers']), 2),
                'network_tx_mb': round(sum(c['network_tx_mb'] for c in stats['containers']), 2)
            }
            
            return stats
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def get_container_logs(self, simulation_name: str, container_name: str, tail: int = 100) -> List[str]:
        """Get logs from a specific container"""
        try:
            client = self._ensure_client()
            if client is None:
                return ["Docker daemon not available"]

            container = client.containers.get(container_name)
            logs = container.logs(tail=tail, timestamps=True).decode('utf-8')
            return logs.split('\n')
        except Exception as e:
            return [f"Error getting logs: {str(e)}"]
    
    def check_health(self, simulation_name: str) -> Dict[str, Any]:
        """Check overall health of simulation"""
        try:
            client = self._ensure_client()
            if client is None:
                return {
                    'status': 'not_available',
                    'healthy': False,
                    'message': 'Docker daemon not available'
                }

            containers = client.containers.list(
                filters={'network': f'{simulation_name}-network'}
            )

            if not containers:
                return {
                    'status': 'not_running',
                    'healthy': False,
                    'message': 'No containers running'
                }
            
            health_checks = []
            all_healthy = True
            
            for container in containers:
                # Check container status
                is_running = container.status == 'running'
                
                # Check health if available
                health_status = container.attrs.get('State', {}).get('Health', {}).get('Status', 'none')
                is_healthy = health_status in ['healthy', 'none']  # 'none' means no health check defined
                
                health_checks.append({
                    'container': container.name,
                    'running': is_running,
                    'health_status': health_status,
                    'healthy': is_healthy and is_running
                })
                
                if not (is_healthy and is_running):
                    all_healthy = False
            
            return {
                'status': 'running',
                'healthy': all_healthy,
                'checks': health_checks,
                'message': 'All services healthy' if all_healthy else 'Some services unhealthy'
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'healthy': False,
                'message': str(e)
            }
