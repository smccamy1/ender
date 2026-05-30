"""
Organization Structure Generation Agent
"""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from simulator.core.models import OrganizationSize, Industry


class OrgStructureAgent(BaseAgent):
    """Generates realistic organizational hierarchies and employee structures"""
    
    def get_system_prompt(self) -> str:
        return """You are an experienced organizational design consultant with expertise in:
        - Corporate organizational structures and hierarchies
        - Department design and reporting relationships
        - Headcount planning and scaling patterns
        - Role definitions and career ladders
        - Organizational charts and span of control
        - Industry-specific organizational patterns
        - Executive leadership structures
        - Functional vs matrix organizations
        
        Generate realistic, well-structured organizations that match industry standards
        and company size. Consider realistic reporting ratios (e.g., 5-8 direct reports
        for managers, flatter structures for startups, more hierarchical for enterprises)."""
    
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate complete organizational structure
        
        Args:
            context: Dictionary containing:
                - company_name: str
                - size: OrganizationSize or int (number of employees)
                - industry: Industry
                - culture: str (optional, e.g., 'startup', 'corporate', 'hybrid')
        
        Returns:
            Dictionary with org structure including departments, roles, employees
        """
        company_name = context.get('company_name', 'Company')
        size = context.get('size', OrganizationSize.MEDIUM)
        industry = context.get('industry', Industry.SAAS)
        culture = context.get('culture', 'balanced')
        
        # Convert size to approximate employee count if needed
        if isinstance(size, OrganizationSize):
            size_map = {
                OrganizationSize.STARTUP: 35,
                OrganizationSize.SMALL: 150,
                OrganizationSize.MEDIUM: 500,
                OrganizationSize.LARGE: 2000,
                OrganizationSize.ENTERPRISE: 7500
            }
            target_count = size_map.get(size, 500)
            size_name = size.value
        else:
            target_count = size
            size_name = self._categorize_size(size)
        
        prompt = f"""Generate a complete, realistic organizational structure for '{company_name}',
        a {size_name} {industry.value} company with approximately {target_count} employees.
        
        Company Culture: {culture}
        
        Generate:
        
        1. **Executive Leadership Team**
           - CEO and C-suite executives
           - VP-level leaders
           - Realistic reporting structure
        
        2. **Departments**
           - All major departments appropriate for a {industry.value} company
           - Department heads and leadership
           - Approximate headcount per department
        
        3. **Sample Employees** (generate 15-25 representative employees across levels)
           - Mix of executives, managers, and individual contributors
           - Realistic names and titles
           - Departments and reporting relationships
           - Seniority levels (entry, mid, senior, staff, principal, executive)
           - Email addresses following pattern: firstname.lastname@{company_name.lower().replace(' ', '')}.com
        
        Make it realistic for {industry.value}:
        - Include industry-specific departments (e.g., SaaS needs Customer Success, Finance needs Risk Management)
        - Consider company stage (early stage = flatter, enterprise = more layers)
        - Realistic ratios: Engineering might be 40% of headcount for SaaS, 10% for retail
        - Include support functions: HR, Finance, Legal, IT, Operations
        
        Organizational principles:
        - 5-8 direct reports per manager (ideal)
        - 2-4 management layers for {size_name} company
        - Clear reporting lines
        - No reporting cycles
        """
        
        schema = {
            "company_name": "string",
            "total_employees": "number",
            "leadership": {
                "ceo": {
                    "name": "string",
                    "email": "string"
                },
                "executives": [
                    {
                        "name": "string",
                        "title": "string",
                        "department": "string",
                        "email": "string",
                        "reports_to": "CEO"
                    }
                ]
            },
            "departments": [
                {
                    "name": "string",
                    "description": "string",
                    "head": "string",
                    "headcount": "number",
                    "sub_departments": ["string"]
                }
            ],
            "employees": [
                {
                    "id": "number",
                    "name": "string",
                    "email": "string",
                    "title": "string",
                    "department": "string",
                    "level": "string (entry, mid-level, senior, staff, principal, executive)",
                    "reports_to": "string or null",
                    "location": "string (city, country or 'Remote')"
                }
            ],
            "org_chart_levels": "number"
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            system_prompt=self.get_system_prompt(),
            max_tokens=6000
        )
        
        # Ensure we have the expected structure
        if 'employees' not in result:
            result['employees'] = []
        if 'departments' not in result:
            result['departments'] = []
        
        return result
    
    def generate_employee_details(
        self,
        role: str,
        department: str,
        company_name: str
    ) -> Dict[str, Any]:
        """Generate detailed profile for a single employee"""
        
        prompt = f"""Generate a detailed employee profile for:
        
        Role: {role}
        Department: {department}
        Company: {company_name}
        
        Include:
        - Full name (realistic, diverse)
        - Email address
        - Job title
        - Seniority level
        - Skills and expertise (3-5 key skills)
        - Years of experience
        - Location (city or "Remote")
        - Brief bio (2-3 sentences)
        """
        
        schema = {
            "name": "string",
            "email": "string",
            "title": "string",
            "department": "string",
            "level": "string",
            "skills": ["string"],
            "years_experience": "number",
            "location": "string",
            "bio": "string"
        }
        
        return self.generate_structured_output(
            prompt=prompt,
            output_schema=schema
        )
    
    def expand_department(
        self,
        department_name: str,
        target_headcount: int,
        industry: Industry
    ) -> List[Dict[str, Any]]:
        """Generate detailed employee list for a specific department"""
        
        prompt = f"""Generate a complete employee roster for the {department_name} department
        of a {industry.value} company.
        
        Target headcount: {target_headcount}
        
        Include appropriate mix of:
        - Department head / VP
        - Directors / Senior managers
        - Managers
        - Senior individual contributors
        - Mid-level employees
        - Junior employees
        
        Make the org chart realistic with proper reporting relationships.
        """
        
        schema = {
            "employees": [
                {
                    "name": "string",
                    "title": "string",
                    "level": "string",
                    "reports_to": "string or null",
                    "email": "string"
                }
            ]
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            max_tokens=4000
        )
        
        return result.get('employees', [])
    
    def _categorize_size(self, employee_count: int) -> str:
        """Categorize company by employee count"""
        if employee_count < 50:
            return "startup"
        elif employee_count < 250:
            return "small"
        elif employee_count < 1000:
            return "medium"
        elif employee_count < 5000:
            return "large"
        else:
            return "enterprise"
