"""
Technology Stack Generation Agent
"""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from simulator.core.models import (
    OrganizationSize, Industry, TechStack, TechComponent, TechCategory
)


class TechStackAgent(BaseAgent):
    """Generates appropriate technology stacks for organizations"""
    
    def get_system_prompt(self) -> str:
        return """You are a senior technology architect with expertise in:
        - Modern software architecture patterns (microservices, monoliths, serverless)
        - Cloud platforms (AWS, Azure, GCP)
        - Database technologies (SQL, NoSQL, caching)
        - DevOps and CI/CD practices
        - Security and authentication systems
        - Monitoring and observability
        - Scaling patterns for different company sizes
        
        Generate realistic, production-ready technology stacks that match the needs
        of companies at different scales and in different industries."""
    
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate technology stack
        
        Args:
            context: Dictionary containing:
                - size: OrganizationSize
                - industry: Industry
                - architecture_preference: str (optional)
                - cloud_provider: str (optional)
        
        Returns:
            Dictionary with complete tech stack
        """
        size = context.get('size', OrganizationSize.MEDIUM)
        industry = context.get('industry', Industry.SAAS)
        arch_pref = context.get('architecture_preference', 'best-practice')
        cloud = context.get('cloud_provider', 'AWS')
        
        prompt = f"""Generate a complete, production-ready technology stack for a 
        {size.value} {industry.value} company.
        
        Consider:
        - Company size: {size.value} (affects scaling needs, team size, complexity)
        - Industry: {industry.value} (affects compliance, security, performance needs)
        - Cloud provider: {cloud}
        - Architecture preference: {arch_pref}
        
        Include components for:
        1. Frontend (web, mobile if relevant)
        2. Backend (API servers, business logic)
        3. Databases (primary, analytics, caching)
        4. Authentication & authorization
        5. Message queues / event streaming (if appropriate for size)
        6. Monitoring & logging
        7. CI/CD pipeline
        8. Storage solutions
        9. CDN / edge computing (if relevant)
        
        For each component specify:
        - Specific technology/tool name
        - Version (if standard)
        - Purpose and description
        - Port number (if a service)
        - Configuration details
        - Dependencies on other components
        
        Make it realistic for the company size - don't over-engineer for small companies,
        and ensure enterprise-grade solutions for large companies.
        """
        
        schema = {
            "components": [
                {
                    "name": "string",
                    "category": "string (frontend|backend|database|cache|message_queue|auth|monitoring|ci_cd|cloud|storage)",
                    "version": "string or null",
                    "description": "string",
                    "port": "number or null",
                    "config": {},
                    "dependencies": ["string"],
                    "health_check_url": "string or null"
                }
            ],
            "architecture_style": "string (microservices|monolith|hybrid)",
            "deployment_model": "string (cloud|on-premise|hybrid)",
            "cloud_provider": "string or null"
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            system_prompt=self.get_system_prompt()
        )
        
        return result
    
    def generate_docker_compose(
        self,
        tech_stack: TechStack,
        simulation_name: str
    ) -> str:
        """Generate docker-compose.yml for the tech stack"""
        
        # Create a simplified, working docker-compose for common services
        components = []
        services = {}
        
        # Map tech components to Docker services
        for comp in tech_stack.components:
            comp_name_lower = comp.name.lower().replace(' ', '-')
            
            # Database services
            if 'postgres' in comp_name_lower or 'postgresql' in comp_name_lower:
                services['postgres'] = {
                    'image': 'postgres:15-alpine',
                    'environment': ['POSTGRES_PASSWORD=simpassword', 'POSTGRES_DB=simdb'],
                    'ports': ['5432:5432'],
                    'volumes': ['postgres-data:/var/lib/postgresql/data']
                }
            elif 'mysql' in comp_name_lower:
                services['mysql'] = {
                    'image': 'mysql:8',
                    'environment': ['MYSQL_ROOT_PASSWORD=simpassword', 'MYSQL_DATABASE=simdb'],
                    'ports': ['3306:3306'],
                    'volumes': ['mysql-data:/var/lib/mysql']
                }
            elif 'mongodb' in comp_name_lower or 'mongo' in comp_name_lower:
                services['mongodb'] = {
                    'image': 'mongo:7',
                    'environment': ['MONGO_INITDB_ROOT_USERNAME=admin', 'MONGO_INITDB_ROOT_PASSWORD=simpassword'],
                    'ports': ['27017:27017'],
                    'volumes': ['mongo-data:/data/db']
                }
            elif 'redis' in comp_name_lower:
                services['redis'] = {
                    'image': 'redis:7-alpine',
                    'ports': ['6379:6379'],
                    'command': 'redis-server --requirepass simpassword'
                }
            # Message queues
            elif 'rabbitmq' in comp_name_lower:
                services['rabbitmq'] = {
                    'image': 'rabbitmq:3-management-alpine',
                    'environment': ['RABBITMQ_DEFAULT_USER=admin', 'RABBITMQ_DEFAULT_PASS=simpassword'],
                    'ports': ['5672:5672', '15672:15672']
                }
            elif 'kafka' in comp_name_lower:
                services['zookeeper'] = {
                    'image': 'confluentinc/cp-zookeeper:latest',
                    'environment': ['ZOOKEEPER_CLIENT_PORT=2181']
                }
                services['kafka'] = {
                    'image': 'confluentinc/cp-kafka:latest',
                    'depends_on': ['zookeeper'],
                    'ports': ['9092:9092'],
                    'environment': [
                        'KAFKA_ZOOKEEPER_CONNECT=zookeeper:2181',
                        'KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://localhost:9092',
                        'KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1'
                    ]
                }
        
        # Add custom API service (FastAPI)
        api_env = ['DATABASE_URL=postgresql://postgres:simpassword@postgres:5432/simdb']
        api_depends = ['postgres']
        
        # Only add Redis if it's in the services
        if 'redis' in services:
            api_env.append('REDIS_URL=redis://:simpassword@redis:6379/0')
            api_depends.append('redis')
        
        services['api'] = {
            'build': './services/api',
            'container_name': f'{simulation_name}-api',
            'ports': ['8000:8000'],
            'environment': api_env,
            'depends_on': api_depends,
            'restart': 'unless-stopped'
        }
        
        # Add frontend service (React)
        services['frontend'] = {
            'build': './services/frontend',
            'container_name': f'{simulation_name}-frontend',
            'ports': ['3000:3000'],
            'environment': ['REACT_APP_API_URL=http://localhost:8000'],
            'depends_on': ['api'],
            'restart': 'unless-stopped'
        }
        
        # Update postgres with init script volume
        if 'postgres' in services:
            if 'volumes' not in services['postgres']:
                services['postgres']['volumes'] = []
            services['postgres']['volumes'].append('./database/init:/docker-entrypoint-initdb.d:ro')
            services['postgres']['container_name'] = f'{simulation_name}-postgres'
            services['postgres']['restart'] = 'unless-stopped'
        
        # Update redis with container name
        if 'redis' in services:
            services['redis']['container_name'] = f'{simulation_name}-redis'
            services['redis']['restart'] = 'unless-stopped'
        
        # Build the docker-compose YAML
        import yaml
        
        # Extract named volumes (not bind mounts like ./services)
        named_volumes = {}
        for service in services.values():
            for vol in service.get('volumes', []):
                if ':' in vol:
                    vol_name = vol.split(':')[0]
                    # Only add if it's not a path (doesn't start with . or /)
                    if not vol_name.startswith('.') and not vol_name.startswith('/'):
                        named_volumes[vol_name] = {}
        
        compose = {
            'version': '3.8',
            'services': services,
            'networks': {
                'default': {
                    'name': f'{simulation_name}-network'
                }
            }
        }
        
        if named_volumes:
            compose['volumes'] = named_volumes
        
        return yaml.dump(compose, default_flow_style=False, sort_keys=False)
    
    def generate_service_code(
        self,
        component: TechComponent,
        context: Dict[str, Any]
    ) -> Dict[str, str]:
        """Generate basic service code for a component"""
        if component.category not in [TechCategory.FRONTEND, TechCategory.BACKEND]:
            return {}
        
        prompt = f"""Generate starter code for this service:
        
        Component: {component.name}
        Category: {component.category}
        Description: {component.description}
        
        Context:
        - Industry: {context.get('industry', 'general')}
        - Company: {context.get('company_name', 'Company')}
        
        Generate:
        1. Main application file with basic structure
        2. Configuration file
        3. README with setup instructions
        4. Basic API endpoints or pages (as appropriate)
        
        Make it realistic but keep it simple - this is a simulation environment.
        Include comments explaining the structure.
        """
        
        response = self.generate_completion(
            prompt=prompt,
            system_prompt=self.get_system_prompt()
        )
        
        # Parse out individual files from the response
        files = self._parse_code_files(response)
        return files
    
    def _format_tech_stack(self, tech_stack: TechStack) -> str:
        """Format tech stack for prompt"""
        lines = [
            f"Architecture: {tech_stack.architecture_style}",
            f"Deployment: {tech_stack.deployment_model}",
            f"Cloud: {tech_stack.cloud_provider or 'N/A'}",
            "\nComponents:"
        ]
        
        by_category = {}
        for comp in tech_stack.components:
            category = comp.category.value
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(comp)
        
        for category, components in by_category.items():
            lines.append(f"\n{category.upper()}:")
            for comp in components:
                port_info = f" (port {comp.port})" if comp.port else ""
                lines.append(f"  - {comp.name}{port_info}: {comp.description}")
        
        return "\n".join(lines)
    
    def _parse_code_files(self, response: str) -> Dict[str, str]:
        """Parse multiple code files from AI response"""
        import re
        
        files = {}
        
        # Look for file blocks like "## filename.ext" or "**filename.ext**" followed by code
        file_pattern = r'(?:##\s*|#\s*|\*\*)([\w\-\.\/]+\.\w+)(?:\*\*)?[:\s]*\n+```(?:\w+)?\s*(.+?)\s*```'
        matches = re.finditer(file_pattern, response, re.DOTALL)
        
        for match in matches:
            filename = match.group(1).strip()
            content = match.group(2).strip()
            files[filename] = content
        
        return files
