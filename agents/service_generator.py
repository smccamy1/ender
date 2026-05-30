"""
Service Code Generator - Creates working service implementations
"""

from typing import Dict, Any, List
from pathlib import Path
from agents.base_agent import BaseAgent


class ServiceGenerator(BaseAgent):
    """Generates working code for microservices"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert software architect who generates production-quality service code.
        
Your responsibilities:
- Generate working REST API services
- Create database models and migrations
- Implement authentication and authorization
- Add proper error handling
- Include logging and monitoring
- Write Dockerfiles
- Create configuration files
- Include basic tests

Generate clean, idiomatic code that follows best practices for each technology."""
    
    def generate(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Main generation method (required by BaseAgent)"""
        service_type = params.get('type', 'api')
        
        if service_type == 'api':
            return self.generate_api_service(
                service_name=params.get('name', 'api'),
                tech_stack=params.get('tech_stack', []),
                business_domains=params.get('business_domains', []),
                port=params.get('port', 8000)
            )
        elif service_type == 'frontend':
            return self.generate_frontend_service(
                service_name=params.get('name', 'frontend'),
                tech_stack=params.get('tech_stack', []),
                api_url=params.get('api_url', 'http://localhost:8000')
            )
        else:
            return {}

    def generate_api_service(
        self,
        service_name: str,
        tech_stack: List[str],
        business_domains: List[Any],
        port: int = 8000
    ) -> Dict[str, str]:
        """Generate a complete API service"""
        
        # Determine the backend framework
        framework = self._detect_framework(tech_stack)
        
        prompt = f"""Generate a complete REST API service:

Service Name: {service_name}
Framework: {framework}
Port: {port}

Business Domains:
{self._format_domains(business_domains)}

Generate:
1. Main application file with API routes
2. Database models
3. Configuration file
4. Requirements/dependencies file
5. Dockerfile
6. README with setup instructions
7. Basic CRUD endpoints for main entities
8. Health check endpoint
9. Error handling middleware
10. Basic authentication

Return JSON with:
{{
    "main.py" (or appropriate): "...",
    "models.py": "...",
    "config.py": "...",
    "requirements.txt": "...",
    "Dockerfile": "...",
    "README.md": "...",
    ".env.example": "..."
}}

Make it production-ready with proper structure."""

        result = self.generate_json(
            prompt=prompt,
            system_prompt=self.get_system_prompt()
        )
        
        return result
    
    def generate_frontend_service(
        self,
        service_name: str,
        tech_stack: List[str],
        api_url: str = "http://localhost:8000"
    ) -> Dict[str, str]:
        """Generate a frontend application"""
        
        framework = self._detect_frontend_framework(tech_stack)
        
        prompt = f"""Generate a complete frontend application:

Service Name: {service_name}
Framework: {framework}
API URL: {api_url}

Generate:
1. Main application component
2. Key page components (Dashboard, Login, etc.)
3. API client/service layer
4. Routing configuration
5. Package.json with dependencies
6. Dockerfile
7. Environment configuration
8. README

Return JSON with file paths as keys and content as values.

Make it modern and functional with proper component structure."""

        result = self.generate_json(
            prompt=prompt,
            system_prompt=self.get_system_prompt()
        )
        
        return result
    
    def generate_database_setup(
        self,
        db_type: str,
        models: List[Dict[str, Any]],
        sample_data: Dict[str, Any]
    ) -> Dict[str, str]:
        """Generate database initialization scripts"""
        
        prompt = f"""Generate database setup scripts for {db_type}:

Models:
{self._format_models(models)}

Sample Data:
{len(sample_data.get('customers', []))} customers
{len(sample_data.get('products', []))} products
{len(sample_data.get('transactions', []))} transactions

Generate:
1. Schema creation (CREATE TABLE statements)
2. Indexes for performance
3. Initial data insertion
4. Migration script
5. Seed data script

Return JSON with:
{{
    "schema.sql": "...",
    "indexes.sql": "...",
    "seed.sql": "...",
    "init.sh": "bash script to run all"
}}"""

        result = self.generate_json(
            prompt=prompt,
            system_prompt=self.get_system_prompt()
        )
        
        return result
    
    def generate_docker_service_config(
        self,
        service_name: str,
        service_type: str,
        dependencies: List[str],
        environment: Dict[str, str],
        port: int
    ) -> Dict[str, Any]:
        """Generate Docker configuration for a service"""
        
        return {
            'image': self._get_base_image(service_type),
            'container_name': f'{{{{SIM_NAME}}}}-{service_name}',
            'build': {
                'context': f'./services/{service_name}',
                'dockerfile': 'Dockerfile'
            },
            'ports': [f'{port}:{port}'],
            'environment': environment,
            'depends_on': dependencies,
            'restart': 'unless-stopped',
            'healthcheck': {
                'test': f'curl -f http://localhost:{port}/health || exit 1',
                'interval': '30s',
                'timeout': '10s',
                'retries': 3
            }
        }
    
    def _detect_framework(self, tech_stack: List[str]) -> str:
        """Detect backend framework from tech stack"""
        stack_lower = ' '.join(tech_stack).lower()
        
        if 'fastapi' in stack_lower or 'fast api' in stack_lower:
            return 'FastAPI'
        elif 'django' in stack_lower:
            return 'Django'
        elif 'flask' in stack_lower:
            return 'Flask'
        elif 'express' in stack_lower or 'node' in stack_lower:
            return 'Express.js'
        elif 'spring' in stack_lower:
            return 'Spring Boot'
        else:
            return 'FastAPI'  # Default
    
    def _detect_frontend_framework(self, tech_stack: List[str]) -> str:
        """Detect frontend framework from tech stack"""
        stack_lower = ' '.join(tech_stack).lower()
        
        if 'react' in stack_lower:
            return 'React'
        elif 'vue' in stack_lower:
            return 'Vue.js'
        elif 'angular' in stack_lower:
            return 'Angular'
        elif 'svelte' in stack_lower:
            return 'Svelte'
        else:
            return 'React'  # Default
    
    def _get_base_image(self, service_type: str) -> str:
        """Get appropriate base Docker image"""
        images = {
            'python': 'python:3.11-slim',
            'node': 'node:18-alpine',
            'java': 'openjdk:17-slim',
            'go': 'golang:1.21-alpine',
            'rust': 'rust:1.75-slim'
        }
        return images.get(service_type.lower(), 'python:3.11-slim')
    
    def _format_domains(self, domains: List[Any]) -> str:
        """Format business domains for prompt"""
        if not domains:
            return "General business domain"
        
        result = []
        for domain in domains:
            if isinstance(domain, dict):
                result.append(f"- {domain.get('name', 'Unknown')}: {domain.get('description', '')}")
            else:
                result.append(f"- {domain.name}: {domain.description}")
        return '\n'.join(result)
    
    def _format_models(self, models: List[Dict[str, Any]]) -> str:
        """Format models for prompt"""
        return '\n'.join([f"- {m.get('name', 'Unknown')}" for m in models])
