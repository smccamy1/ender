"""
Business Domain Generation Agent
"""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from simulator.core.models import Industry, BusinessDomain


class DomainAgent(BaseAgent):
    """Generates business domains and Lines of Business (LOBs)"""
    
    def get_system_prompt(self) -> str:
        return """You are a business analyst and domain expert with deep knowledge of:
        - Business models and revenue streams across industries
        - Lines of Business (LOB) structures
        - Domain-driven design
        - Key performance indicators and metrics
        - Business processes and workflows
        - Cross-functional business operations
        
        Generate realistic business domains that reflect how real companies operate."""
    
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate business domains and LOBs
        
        Args:
            context: Dictionary containing:
                - industry: Industry
                - company_name: str
                - size: OrganizationSize
                - departments: List[str] (optional)
        
        Returns:
            Dictionary with business domains
        """
        industry = context.get('industry', Industry.SAAS)
        company_name = context.get('company_name', 'Company')
        size = context.get('size', 'medium')
        departments = context.get('departments', [])
        
        dept_context = ""
        if departments:
            dept_context = f"\n\nDepartments in the organization: {', '.join(departments)}"
        
        prompt = f"""Generate comprehensive business domains and Lines of Business (LOBs) 
        for '{company_name}', a {size} {industry.value} company.
        
        {dept_context}
        
        For each business domain/LOB, include:
        1. Name and clear description
        2. Approximate percentage of company revenue (should sum to ~100%)
        3. Key business metrics and KPIs
        4. Technology systems that support this domain
        5. Departments that own or contribute to this domain
        
        Make it realistic for a {industry.value} company:
        - Include primary revenue-generating domains
        - Include support domains (operations, IT, etc.)
        - Consider the full value chain
        - Think about customer-facing vs internal domains
        
        Examples of domains:
        - E-commerce: Product Catalog, Order Management, Payment Processing, Fulfillment
        - SaaS: Subscription Management, Product Development, Customer Success, Platform Operations
        - FinTech: Payments, Lending, Compliance, Risk Management
        """
        
        schema = {
            "domains": [
                {
                    "name": "string",
                    "description": "string",
                    "revenue_percentage": "number or null",
                    "key_metrics": ["string"],
                    "systems": ["string"],
                    "departments": ["string"]
                }
            ]
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            system_prompt=self.get_system_prompt()
        )
        
        return result
    
    def generate_domain_data_models(
        self,
        domain: BusinessDomain
    ) -> Dict[str, Any]:
        """Generate data models for a business domain"""
        prompt = f"""Generate data models for the '{domain.name}' business domain.
        
        Domain description: {domain.description}
        Key metrics: {', '.join(domain.key_metrics)}
        
        Create:
        1. Main entities/tables with fields
        2. Relationships between entities
        3. Sample data structure
        4. Key workflows and state transitions
        
        Format as database schema (tables, columns, types, relationships).
        Make it realistic and production-like but keep it focused on the essentials.
        """
        
        schema = {
            "entities": [
                {
                    "name": "string",
                    "description": "string",
                    "fields": [
                        {
                            "name": "string",
                            "type": "string",
                            "required": "boolean",
                            "description": "string"
                        }
                    ],
                    "relationships": [
                        {
                            "to": "string",
                            "type": "string (one-to-one|one-to-many|many-to-many)",
                            "description": "string"
                        }
                    ]
                }
            ],
            "workflows": [
                {
                    "name": "string",
                    "description": "string",
                    "steps": ["string"],
                    "entities_involved": ["string"]
                }
            ]
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            system_prompt=self.get_system_prompt()
        )
        
        return result
    
    def generate_sample_data(
        self,
        domain: BusinessDomain,
        entity_name: str,
        count: int = 100
    ) -> List[Dict[str, Any]]:
        """Generate sample data for a domain entity"""
        prompt = f"""Generate {count} realistic sample records for the '{entity_name}' 
        entity in the '{domain.name}' domain.
        
        Domain context: {domain.description}
        
        Make the data realistic and varied, including:
        - Proper data types and formats
        - Realistic values and distributions
        - Related/consistent data across fields
        - Edge cases (some nulls, various statuses, etc.)
        
        Return as a JSON array of objects.
        """
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema={"records": [{}]},
            system_prompt=self.get_system_prompt()
        )
        
        return result.get('records', [])
