"""
Docker Compose Generator
------------------------
Generates docker-compose.yml from ServiceDefinition objects
"""

from typing import List, Dict, Any
from pathlib import Path
import yaml
from simulator.modules.base_module import ServiceDefinition


def generate_docker_compose(
    services: List[ServiceDefinition],
    project_name: str,
    output_path: Path = None
) -> str:
    """
    Generate docker-compose.yml content from ServiceDefinition objects
    
    Args:
        services: List of ServiceDefinition objects
        project_name: Name for the docker-compose project
        output_path: Optional path to write the file
        
    Returns:
        Docker compose YAML content as string
    """
    compose_config = {
        'version': '3.8',
        'services': {},
        'networks': {
            'sim-network': {
                'driver': 'bridge',
                'name': f'{project_name}-network'
            }
        }
    }
    
    # Convert ServiceDefinition objects to docker-compose format
    for service in services:
        service_config = {}
        
        # Image or build
        if service.build_context:
            service_config['build'] = {
                'context': service.build_context
            }
            if service.dockerfile:
                service_config['build']['dockerfile'] = service.dockerfile
            service_config['image'] = service.image
        else:
            service_config['image'] = service.image
        
        # Container name
        service_config['container_name'] = f"{project_name}_{service.name}"
        
        # Ports
        if service.ports:
            service_config['ports'] = [
                f"{host}:{container}" for host, container in service.ports.items()
            ]
        
        # Environment variables
        if service.environment:
            service_config['environment'] = service.environment
        
        # Networks
        if service.networks:
            service_config['networks'] = service.networks
        
        # Volumes
        if service.volumes:
            service_config['volumes'] = service.volumes
        
        # Dependencies
        if service.depends_on:
            service_config['depends_on'] = service.depends_on
        
        # Health check
        if service.healthcheck:
            service_config['healthcheck'] = {
                'test': ['CMD', 'curl', '-f', f'http://localhost:{list(service.ports.values())[0]}{service.healthcheck}'],
                'interval': '30s',
                'timeout': '10s',
                'retries': 3,
                'start_period': '40s'
            }
        
        # Restart policy
        service_config['restart'] = 'unless-stopped'
        
        compose_config['services'][service.name] = service_config
    
    # Convert to YAML
    yaml_content = yaml.dump(compose_config, default_flow_style=False, sort_keys=False)
    
    # Write to file if path provided
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(yaml_content)
        print(f"✅ Generated docker-compose.yml: {output_path}")
    
    return yaml_content


def build_docker_images(services: List[ServiceDefinition], verbose: bool = True) -> bool:
    """
    Build Docker images for services that have build_context
    
    Args:
        services: List of ServiceDefinition objects
        verbose: Print build output
        
    Returns:
        True if all builds succeeded
    """
    import subprocess
    
    success = True
    
    for service in services:
        if not service.build_context:
            continue
            
        print(f"🐳 Building {service.image}...")
        
        cmd = [
            'docker', 'build',
            '-t', service.image,
            '-f', f"{service.build_context}/{service.dockerfile or 'Dockerfile'}",
            service.build_context
        ]
        
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=not verbose,
                text=True
            )
            
            print(f"✅ Built {service.image}")
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to build {service.image}")
            if not verbose and e.stderr:
                print(e.stderr)
            success = False
    
    return success


def start_compose_services(compose_file: Path, project_name: str) -> bool:
    """
    Start services using docker-compose
    
    Args:
        compose_file: Path to docker-compose.yml
        project_name: Project name for docker-compose
        
    Returns:
        True if services started successfully
    """
    import subprocess
    
    print(f"🚀 Starting services for {project_name}...")
    
    cmd = [
        'docker-compose',
        '-f', str(compose_file),
        '-p', project_name,
        'up', '-d'
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"✅ Services started for {project_name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start services: {e.stderr}")
        return False


def stop_compose_services(compose_file: Path, project_name: str, remove_volumes: bool = False) -> bool:
    """
    Stop services using docker-compose
    
    Args:
        compose_file: Path to docker-compose.yml
        project_name: Project name for docker-compose
        remove_volumes: Whether to remove volumes
        
    Returns:
        True if services stopped successfully
    """
    import subprocess
    
    print(f"🛑 Stopping services for {project_name}...")
    
    cmd = [
        'docker-compose',
        '-f', str(compose_file),
        '-p', project_name,
        'down'
    ]
    
    if remove_volumes:
        cmd.append('-v')
    
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"✅ Services stopped for {project_name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to stop services: {e.stderr}")
        return False


def get_service_status(project_name: str) -> Dict[str, Any]:
    """
    Get status of running services
    
    Args:
        project_name: Project name for docker-compose
        
    Returns:
        Dictionary with service status information
    """
    import subprocess
    import json
    
    try:
        # Get containers for this project
        result = subprocess.run(
            ['docker', 'ps', '--filter', f'name={project_name}_', '--format', '{{json .}}'],
            capture_output=True,
            text=True,
            check=True
        )
        
        containers = []
        for line in result.stdout.strip().split('\n'):
            if line:
                containers.append(json.loads(line))
        
        return {
            'running': len(containers),
            'containers': containers
        }
    except subprocess.CalledProcessError:
        return {'running': 0, 'containers': []}
