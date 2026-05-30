"""
Simulation Orchestrator - Coordinates all agents to create complete simulations
"""

from pathlib import Path
from typing import Dict, Any, Optional, List
import json
import yaml
from datetime import datetime

from simulator.core.models import (
    SimulationConfig, OrganizationStructure, TechStack,
    OrganizationSize, Industry, Department, Employee, BusinessDomain
)
from simulator.core.config import Config
from simulator.modules.registry import ModuleRegistry
from simulator.modules.base_module import ServiceDefinition
from agents.org_structure_agent import OrgStructureAgent
from agents.tech_stack_agent import TechStackAgent
from agents.domain_agent import DomainAgent
from agents.data_agent import DataAgent
from agents.service_generator import ServiceGenerator
from simulator.docker_compose import (
    generate_docker_compose, build_docker_images, 
    start_compose_services, stop_compose_services, get_service_status
)


class SimulationOrchestrator:
    """Orchestrates the creation of complete simulation environments"""
    
    def __init__(self):
        Config.ensure_directories()
        self.org_agent = OrgStructureAgent()
        self.tech_agent = TechStackAgent()
        self.domain_agent = DomainAgent()
        self.data_agent = DataAgent()
        self.service_generator = ServiceGenerator()
        
        # Initialize module registry and discover modules
        self.module_registry = ModuleRegistry()
        modules_dir = Path(__file__).parent / 'modules'
        if modules_dir.exists():
            self.module_registry.discover_modules(modules_dir)
    
    def clone_simulation(
        self,
        source_name: str,
        new_name: str,
        scale: Optional[float] = None
    ) -> Path:
        """Clone an existing simulation with optional scaling"""
        import shutil
        
        source_path = Config.get_simulation_dir(source_name)
        if not source_path.exists():
            raise ValueError(f"Source simulation '{source_name}' does not exist")
        
        new_path = Config.get_simulation_dir(new_name)
        if new_path.exists():
            raise ValueError(f"Simulation '{new_name}' already exists")
        
        # Copy the entire simulation directory
        shutil.copytree(source_path, new_path)
        
        # Update the configuration
        config_file = new_path / "simulation.json"
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        config['name'] = new_name
        config['created_at'] = datetime.now().isoformat()
        config['metadata']['cloned_from'] = source_name
        config['metadata']['cloned_at'] = datetime.now().isoformat()
        
        # Apply scaling if provided
        if scale and scale != 1.0:
            if 'organization' in config:
                orig_count = config['organization'].get('employee_count', 0)
                config['organization']['employee_count'] = int(orig_count * scale)
            config['metadata']['scale_factor'] = scale
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        # Update docker-compose network name
        compose_file = new_path / "docker-compose.yml"
        if compose_file.exists():
            with open(compose_file, 'r') as f:
                compose = yaml.safe_load(f)
            
            if 'networks' in compose and 'default' in compose['networks']:
                compose['networks']['default']['name'] = f'{new_name}-network'
            
            # Update container names
            for service in compose.get('services', {}).values():
                if 'container_name' in service:
                    service['container_name'] = service['container_name'].replace(source_name, new_name)
            
            with open(compose_file, 'w') as f:
                yaml.dump(compose, f, default_flow_style=False)
        
        return new_path
    
    def export_simulation(self, name: str, export_path: Path) -> Path:
        """Export simulation configuration and code"""
        import tarfile
        
        sim_path = Config.get_simulation_dir(name)
        if not sim_path.exists():
            raise ValueError(f"Simulation '{name}' does not exist")
        
        export_file = export_path / f"{name}-export.tar.gz"
        
        with tarfile.open(export_file, "w:gz") as tar:
            tar.add(sim_path, arcname=name)
        
        return export_file
    
    def import_simulation(self, import_file: Path, new_name: Optional[str] = None) -> Path:
        """Import simulation from exported file"""
        import tarfile
        
        if not import_file.exists():
            raise ValueError(f"Import file '{import_file}' does not exist")
        
        with tarfile.open(import_file, "r:gz") as tar:
            # Extract to temporary location
            import tempfile
            with tempfile.TemporaryDirectory() as tmpdir:
                tar.extractall(tmpdir)
                
                # Find the simulation directory
                extracted = list(Path(tmpdir).iterdir())[0]
                
                # Determine target name
                target_name = new_name or extracted.name
                target_path = Config.get_simulation_dir(target_name)
                
                if target_path.exists():
                    raise ValueError(f"Simulation '{target_name}' already exists")
                
                # Move to simulations directory
                import shutil
                shutil.move(str(extracted), str(target_path))
                
                # Update name if changed
                if new_name:
                    config_file = target_path / "simulation.json"
                    with open(config_file, 'r') as f:
                        config = json.load(f)
                    config['name'] = new_name
                    with open(config_file, 'w') as f:
                        json.dump(config, f, indent=2)
        
        return target_path
    
    def _parse_departments(self, dept_data: list) -> list:
        """Recursively parse department data into Department objects"""
        departments = []
        for dept_dict in dept_data:
            # Handle sub_departments recursively
            sub_depts = dept_dict.get('sub_departments', [])
            if sub_depts:
                dept_dict['sub_departments'] = self._parse_departments(sub_depts)
            else:
                dept_dict['sub_departments'] = []
            
            # Create Department object
            departments.append(Department(**dept_dict))
        
        return departments
    
    def create_simulation(
        self,
        name: str,
        template: str,
        size: Optional[str] = None,
        industry: Optional[str] = None,
        config_path: Optional[Path] = None,
        modules: Optional[Dict[str, Dict[str, Any]]] = None
    ) -> Path:
        """
        Create a complete simulation
        
        Args:
            name: Name of the simulation
            template: Template type to use
            size: Organization size override
            industry: Industry override
            config_path: Path to custom config file
            modules: Dictionary of module configurations {module_id: module_config}
        
        Returns:
            Path to the created simulation directory
        """
        print(f"Creating simulation '{name}' from template '{template}'...")
        
        # Load template configuration
        template_config = self._load_template(template)
        
        # Override with custom values
        if size:
            template_config['size'] = size
        if industry:
            template_config['industry'] = industry
        
        # Parse enums
        org_size = OrganizationSize(template_config['size'])
        org_industry = Industry(template_config['industry'])
        
        # Generate organizational structure
        print("  Generating organizational structure...")
        org_data = self.org_agent.generate({
            'size': org_size,
            'industry': org_industry,
            'name': name,
            'employee_count': template_config.get('employee_count')
        })
        
        # Parse organization data with recursive department parsing
        departments = self._parse_departments(org_data['departments'])
        executives = [Employee(**exec) for exec in org_data['executives']]
        
        org_structure = OrganizationStructure(
            name=name,
            size=org_size,
            industry=org_industry,
            employee_count=template_config.get('employee_count', 100),
            departments=departments,
            executives=executives,
            description=org_data['description']
        )
        
        # Generate technology stack
        print("  Generating technology stack...")
        tech_data = self.tech_agent.generate({
            'size': org_size,
            'industry': org_industry,
            'architecture_preference': template_config.get('architecture', 'best-practice'),
            'cloud_provider': template_config.get('cloud_provider', 'AWS')
        })
        
        from simulator.core.models import TechComponent, TechCategory
        
        # Parse tech components with proper enum handling
        components = []
        for comp_dict in tech_data['components']:
            # Convert category string to enum
            if 'category' in comp_dict and isinstance(comp_dict['category'], str):
                try:
                    comp_dict['category'] = TechCategory(comp_dict['category'])
                except ValueError:
                    # Try common variations
                    cat_str = comp_dict['category'].lower().replace('-', '_').replace(' ', '_')
                    try:
                        comp_dict['category'] = TechCategory(cat_str)
                    except ValueError:
                        # Default to OTHER if unknown
                        print(f"    [Warning] Unknown category '{comp_dict['category']}', using 'other'")
                        comp_dict['category'] = TechCategory.OTHER
            
            components.append(TechComponent(**comp_dict))
        
        tech_stack = TechStack(
            components=components,
            architecture_style=tech_data['architecture_style'],
            deployment_model=tech_data['deployment_model'],
            cloud_provider=tech_data.get('cloud_provider')
        )
        
        # Generate business domains
        print("  Generating business domains...")
        dept_names = [dept.name for dept in departments]
        domain_data = self.domain_agent.generate({
            'industry': org_industry,
            'company_name': name,
            'size': org_size.value,
            'departments': dept_names
        })
        
        business_domains = [BusinessDomain(**domain) for domain in domain_data['domains']]
        
        # Generate sample data (optional - Phase 1 feature)
        sample_data = {}
        try:
            print("  Generating sample data...")
            sample_data = self.data_agent.generate({
                'business_domains': [domain.dict() for domain in business_domains],
                'organization': org_structure.dict(),
                'industry': org_industry.value,
                'size': org_size.value
            })
        except Exception as e:
            print(f"    [Warning] Sample data generation failed: {str(e)}")
            print("    Continuing without sample data...")
            sample_data = {
                'customers': [],
                'products': [],
                'transactions': [],
                'employees': [],
                'metadata': {'note': 'Sample data generation skipped'}
            }
        
        # Process modules if enabled
        modules_data = {}
        if modules:
            print("  Processing modules...")
            tech_extensions, modules_data = self._process_modules(
                modules,
                org_structure,
                org_size,
                org_industry
            )
            # Add module tech stack extensions
            for ext in tech_extensions:
                components.append(TechComponent(**ext))
        
        # Create simulation config
        metadata = template_config.get('metadata', {})
        if modules:
            metadata['modules'] = {
                'enabled': list(modules.keys()),
                'data': modules_data
            }
        
        sim_config = SimulationConfig(
            name=name,
            template=template,
            size=org_size,
            industry=org_industry,
            organization=org_structure,
            tech_stack=tech_stack,
            business_domains=business_domains,
            created_at=datetime.now(),
            metadata=metadata
        )
        
        # Create simulation directory structure
        print("  Creating simulation files...")
        sim_path = self._create_simulation_files(sim_config, sample_data)
        
        print(f"✓ Simulation created successfully at: {sim_path}")
        return sim_path
    
    def _load_template(self, template: str) -> Dict[str, Any]:
        """Load template configuration"""
        template_path = Config.get_template_dir(template)
        config_file = template_path / "config.yaml"
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                return yaml.safe_load(f)
        
        # Return default config if template doesn't exist yet
        return self._get_default_template_config(template)
    
    def _get_default_template_config(self, template: str) -> Dict[str, Any]:
        """Get default configuration for a template"""
        defaults = {
            'saas-startup': {
                'size': 'small',
                'industry': 'saas',
                'employee_count': 35,
                'architecture': 'monolith-to-microservices',
                'cloud_provider': 'AWS'
            },
            'enterprise-retail': {
                'size': 'enterprise',
                'industry': 'retail',
                'employee_count': 7500,
                'architecture': 'microservices',
                'cloud_provider': 'Azure'
            },
            'financial-services': {
                'size': 'large',
                'industry': 'fintech',
                'employee_count': 2000,
                'architecture': 'microservices',
                'cloud_provider': 'AWS'
            },
            'healthcare-provider': {
                'size': 'large',
                'industry': 'healthcare',
                'employee_count': 3500,
                'architecture': 'hybrid',
                'cloud_provider': 'GCP'
            },
            'tech-company': {
                'size': 'medium',
                'industry': 'saas',
                'employee_count': 250,
                'architecture': 'microservices',
                'cloud_provider': 'AWS'
            },
            'ecommerce': {
                'size': 'medium',
                'industry': 'ecommerce',
                'employee_count': 180,
                'architecture': 'microservices',
                'cloud_provider': 'AWS'
            }
        }
        
        return defaults.get(template, defaults['saas-startup'])
    
    def _create_simulation_files(self, config: SimulationConfig, sample_data: Dict[str, Any]) -> Path:
        """Create all simulation files and directories"""
        sim_path = Config.get_simulation_dir(config.name)
        sim_path.mkdir(parents=True, exist_ok=True)
        
        # Save main config
        config_file = sim_path / "simulation.json"
        with open(config_file, 'w') as f:
            json.dump(json.loads(config.model_dump_json()), f, indent=2, default=str)
        
        # Save sample data
        data_file = sim_path / "data" / "sample_data.json"
        (sim_path / "data").mkdir(exist_ok=True)
        with open(data_file, 'w') as f:
            json.dump(sample_data, f, indent=2, default=str)
        
        # Create directory structure
        (sim_path / "services").mkdir(exist_ok=True)
        (sim_path / "config").mkdir(exist_ok=True)
        (sim_path / "docs").mkdir(exist_ok=True)
        (sim_path / "database" / "init").mkdir(parents=True, exist_ok=True)
        
        # Generate working services
        print("    Generating service code...")
        try:
            self._generate_services(sim_path, config, sample_data)
        except Exception as e:
            print(f"      [Warning] Service generation failed: {str(e)}")
            print("      Creating basic service structure...")
            # Create empty service structure as fallback
            (sim_path / "services" / "api").mkdir(parents=True, exist_ok=True)
            with open(sim_path / "services" / "api" / "README.md", 'w') as f:
                f.write(f"# {config.name} API Service\n\nService code generation in progress...")
        
        # Generate docker-compose.yml
        print("    Generating Docker Compose configuration...")
        docker_compose = self.tech_agent.generate_docker_compose(
            config.tech_stack,
            config.name
        )
        with open(sim_path / "docker-compose.yml", 'w') as f:
            f.write(docker_compose)
        
        # Generate README
        self._create_readme(sim_path, config)
        
        # Generate data schemas
        self._generate_data_schemas(sim_path, config)
        
        return sim_path
    
    def _generate_services(self, sim_path: Path, config: SimulationConfig, sample_data: Dict[str, Any]):
        """Generate working service code"""
        from agents.service_templates import get_fastapi_service, get_react_frontend, get_database_init_script
        
        # Convert business domains to dicts
        domains_data = [
            {
                'name': d.name,
                'description': d.description,
                'key_entities': d.key_entities
            } for d in config.business_domains
        ]
        
        # Generate FastAPI service
        print("      Creating FastAPI service...")
        api_files = get_fastapi_service(
            service_name=config.name,
            domains=domains_data,
            port=8000
        )
        
        # Write API service files
        api_dir = sim_path / "services" / "api"
        api_dir.mkdir(parents=True, exist_ok=True)
        for filename, content in api_files.items():
            file_path = api_dir / filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w') as f:
                f.write(content)
        
        # Generate React frontend
        print("      Creating React frontend...")
        frontend_files = get_react_frontend(
            service_name=config.name,
            api_url="http://localhost:8000"
        )
        
        # Write frontend files
        frontend_dir = sim_path / "services" / "frontend"
        frontend_dir.mkdir(parents=True, exist_ok=True)
        for filename, content in frontend_files.items():
            file_path = frontend_dir / filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w') as f:
                f.write(content)
        
        # Generate database initialization scripts
        db_type = self._detect_database_type([comp.name.lower() for comp in config.tech_stack.components])
        if db_type:
            print(f"      Creating {db_type} initialization scripts...")
            init_script = get_database_init_script(db_type, domains_data)
            
            db_init_dir = sim_path / "database" / "init"
            db_init_dir.mkdir(parents=True, exist_ok=True)
            with open(db_init_dir / "01-init.sql", 'w') as f:
                f.write(init_script)
    
    def _detect_database_type(self, tech_components: List[str]) -> Optional[str]:
        """Detect database type from tech stack"""
        for comp in tech_components:
            if 'postgres' in comp:
                return 'postgresql'
            elif 'mysql' in comp:
                return 'mysql'
            elif 'mongodb' in comp or 'mongo' in comp:
                return 'mongodb'
        return None
    
    def _create_readme(self, sim_path: Path, config: SimulationConfig):
        """Create README for the simulation"""
        readme_content = f"""# {config.name} - Simulation Environment

**Template**: {config.template}
**Industry**: {config.industry.value}
**Size**: {config.size.value} ({config.organization.employee_count} employees)
**Created**: {config.created_at.strftime('%Y-%m-%d %H:%M:%S')}

## Overview

{config.organization.description}

## Organization Structure

### Departments
{self._format_departments(config.organization.departments)}

### Executives
{self._format_executives(config.organization.executives)}

## Technology Stack

**Architecture**: {config.tech_stack.architecture_style}
**Deployment**: {config.tech_stack.deployment_model}
**Cloud Provider**: {config.tech_stack.cloud_provider or 'N/A'}

### Components
{self._format_tech_components(config.tech_stack.components)}

## Business Domains

{self._format_business_domains(config.business_domains)}

## Quick Start

```bash
# Start the simulation
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop the simulation
docker-compose down
```

## Access URLs

See `docker-compose.yml` for port mappings.

## Testing

Run tests against this simulation:
```bash
cd ../..
python -m simulator test {config.name} --agent customer-experience
```
"""
        
        with open(sim_path / "README.md", 'w') as f:
            f.write(readme_content)
    
    def _format_departments(self, departments) -> str:
        lines = []
        for dept in departments:
            lines.append(f"- **{dept.name}** ({dept.employee_count} employees)")
            lines.append(f"  - Led by: {dept.head_title}")
            lines.append(f"  - Functions: {', '.join(dept.functions)}")
        return '\n'.join(lines)
    
    def _format_executives(self, executives) -> str:
        lines = []
        for exec in executives:
            lines.append(f"- **{exec.name}** - {exec.title}")
        return '\n'.join(lines)
    
    def _format_tech_components(self, components) -> str:
        by_category = {}
        for comp in components:
            cat = comp.category.value
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(comp)
        
        lines = []
        for cat, comps in by_category.items():
            lines.append(f"\n**{cat.upper()}**")
            for comp in comps:
                port = f" (port {comp.port})" if comp.port else ""
                lines.append(f"- {comp.name}{port}: {comp.description}")
        
        return '\n'.join(lines)
    
    def _process_modules(
        self,
        modules: Dict[str, Dict[str, Any]],
        org_structure: OrganizationStructure,
        org_size: OrganizationSize,
        org_industry: Industry
    ) -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Process module configurations and extend simulation
        
        Args:
            modules: Dictionary of module configurations
            org_structure: Organization structure
            org_size: Organization size
            org_industry: Industry
        
        Returns:
            Tuple of (tech_extensions, modules_data)
        """
        tech_extensions = []
        modules_data = {}
        
        for module_id, module_config in modules.items():
            print(f"    Processing module: {module_id}")
            
            # Get module class
            module_class = self.module_registry.get_module(module_id)
            if not module_class:
                print(f"      [Warning] Module '{module_id}' not found, skipping")
                continue
            
            # Get tech stack extensions
            try:
                # Create temporary instance to get extensions
                temp_instance = module_class(Path('.'), module_config)
                extensions = temp_instance.get_tech_stack_extensions()
                tech_extensions.extend(extensions)
                print(f"      Added {len(extensions)} tech stack components")
                
                # Generate module-specific data
                simulation_data = {
                    'organization': org_structure.model_dump() if hasattr(org_structure, 'model_dump') else {},
                    'size': org_size.value,
                    'industry': org_industry.value
                }
                
                extended_data = temp_instance.extend_simulation_data(simulation_data)
                
                # Extract module data
                if module_id in extended_data:
                    modules_data[module_id] = extended_data[module_id]
                
            except Exception as e:
                print(f"      [Error] Failed to process module '{module_id}': {e}")
                import traceback
                traceback.print_exc()
        
        return tech_extensions, modules_data

    def _format_business_domains(self, domains) -> str:
        lines = []
        for domain in domains:
            rev = f" ({domain.revenue_percentage}% revenue)" if domain.revenue_percentage else ""
            lines.append(f"### {domain.name}{rev}")
            lines.append(f"\n{domain.description}\n")
            lines.append(f"**Key Metrics**: {', '.join(domain.key_metrics)}")
            lines.append(f"**Systems**: {', '.join(domain.systems)}\n")
        return '\n'.join(lines)
    
    def _generate_service_scaffolding(self, sim_path: Path, config: SimulationConfig):
        """Generate basic service code for custom services"""
        # This would generate starter code for backend/frontend services
        # For now, create placeholder files
        pass
    
    def _generate_data_schemas(self, sim_path: Path, config: SimulationConfig):
        """Generate database schemas for business domains"""
        schemas = {}
        
        for domain in config.business_domains:
            schema_data = self.domain_agent.generate_domain_data_models(domain)
            schemas[domain.name] = schema_data
        
        schema_file = sim_path / "data" / "schemas.json"
        with open(schema_file, 'w') as f:
            json.dump(schemas, f, indent=2)
    
    def start_module_services(self, simulation_name: str, module_id: str = None) -> Dict[str, Any]:
        """
        Start Docker services for a simulation's modules
        
        Args:
            simulation_name: Name of the simulation
            module_id: Optional specific module ID, or all modules if None
            
        Returns:
            Dictionary with status and service information
        """
        sim_path = Config.get_simulation_dir(simulation_name)
        
        if not sim_path.exists():
            return {'success': False, 'error': 'Simulation not found'}
        
        # Load simulation config
        config_file = sim_path / 'simulation.json'
        with open(config_file) as f:
            sim_data = json.load(f)
        
        # Collect services from all enabled modules
        all_services = []
        
        # Get enabled modules from metadata
        metadata = sim_data.get('metadata', {})
        modules_meta = metadata.get('modules', {})
        enabled_modules = modules_meta.get('enabled', [])
        modules_data = modules_meta.get('data', {})
        
        # Filter to specific module if requested
        module_ids = [module_id] if module_id else enabled_modules
        
        for mid in module_ids:
            if mid not in enabled_modules:
                continue
            
            # Get module config from metadata.modules.data.{module_id}
            module_config = modules_data.get(mid, {})
            
            # Get module instance
            module_class = self.module_registry.get_module(mid)
            if not module_class:
                print(f"  Warning: Module '{mid}' not found in registry")
                continue
            
            # Create module instance - BaseModule expects (simulation_path, config)
            module = module_class(sim_path, module_config)
            
            # Set simulation_data for modules that need it
            if hasattr(module, 'simulation_data'):
                module.simulation_data = sim_data
            
            services = module.get_services()
            
            if services:
                print(f"  Found {len(services)} services for module '{mid}'")
                all_services.extend(services)
        
        if not all_services:
            return {
                'success': True,
                'message': 'No services to start',
                'services': []
            }
        
        # Generate docker-compose.yml
        compose_file = sim_path / 'docker-compose.yml'
        generate_docker_compose(
            services=all_services,
            project_name=simulation_name,
            output_path=compose_file
        )
        
        # Build images
        print(f"\n🔨 Building Docker images for {simulation_name}...")
        if not build_docker_images(all_services, verbose=False):
            return {
                'success': False,
                'error': 'Failed to build Docker images',
                'compose_file': str(compose_file)
            }
        
        # Start services
        print(f"\n🚀 Starting services for {simulation_name}...")
        if not start_compose_services(compose_file, simulation_name):
            return {
                'success': False,
                'error': 'Failed to start services',
                'compose_file': str(compose_file)
            }
        
        # Get service endpoints
        endpoints = {}
        for mid in module_ids:
            module_config = modules_data.get(mid, {})
            module_class = self.module_registry.get_module(mid)
            if module_class:
                module = module_class(sim_path, module_config)
                if hasattr(module, 'simulation_data'):
                    module.simulation_data = sim_data
                endpoints[mid] = module.get_service_endpoints()
        
        return {
            'success': True,
            'message': f'Started {len(all_services)} services',
            'services': [s.name for s in all_services],
            'endpoints': endpoints,
            'compose_file': str(compose_file)
        }
    
    def stop_module_services(self, simulation_name: str, remove_volumes: bool = False) -> Dict[str, Any]:
        """
        Stop Docker services for a simulation
        
        Args:
            simulation_name: Name of the simulation
            remove_volumes: Whether to remove volumes
            
        Returns:
            Dictionary with status information
        """
        sim_path = Config.get_simulation_dir(simulation_name)
        compose_file = sim_path / 'docker-compose.yml'
        
        if not compose_file.exists():
            return {
                'success': False,
                'error': 'No docker-compose.yml found'
            }
        
        if stop_compose_services(compose_file, simulation_name, remove_volumes):
            return {
                'success': True,
                'message': f'Stopped services for {simulation_name}'
            }
        else:
            return {
                'success': False,
                'error': 'Failed to stop services'
            }
    
    def get_module_services_status(self, simulation_name: str) -> Dict[str, Any]:
        """
        Get status of running services for a simulation
        
        Args:
            simulation_name: Name of the simulation
            
        Returns:
            Dictionary with service status
        """
        status = get_service_status(simulation_name)
        
        return {
            'simulation': simulation_name,
            'running_containers': status['running'],
            'containers': status['containers']
        }

