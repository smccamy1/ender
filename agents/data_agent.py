"""
Data Generation Agent - Creates realistic sample data for simulations
"""

from typing import Dict, Any, List, Optional
from agents.base_agent import BaseAgent
from simulator.core.models import BusinessDomain, Industry
import random
from datetime import datetime, timedelta


class DataAgent(BaseAgent):
    """Generates realistic sample data for business domains"""
    
    def get_system_prompt(self) -> str:
        return """You are a data architect and database specialist with expertise in:
        - Realistic sample data generation
        - Database schema design
        - Data relationships and foreign keys
        - Business logic and constraints
        - Statistical distributions for realistic data
        - Industry-specific data patterns
        - GDPR and data privacy considerations
        - Testing data vs production patterns
        
        Generate sample data that looks realistic, follows business rules, and
        includes appropriate variety and edge cases for testing."""
    
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate sample data for business domains
        
        Args:
            context: Dictionary containing:
                - domains: List of BusinessDomain objects
                - record_count: Number of records to generate per entity
                - industry: Industry type
                - include_historical: bool (include time-series data)
        
        Returns:
            Dictionary with generated data for each domain
        """
        domains = context.get('domains', [])
        record_count = context.get('record_count', 100)
        industry = context.get('industry', Industry.SAAS)
        include_historical = context.get('include_historical', True)
        
        all_data = {}
        
        for domain in domains:
            domain_name = domain if isinstance(domain, str) else domain.get('name', 'Unknown')
            
            prompt = f"""Generate realistic sample data for the '{domain_name}' business domain
            in a {industry.value} company.
            
            Generate {record_count} sample records with realistic values.
            
            Requirements:
            - Make data realistic and varied (names, amounts, dates, statuses)
            - Include appropriate IDs and relationships between entities
            - Follow business logic (e.g., created_date before updated_date)
            - Include edge cases (nulls where appropriate, boundary values)
            - Use realistic distributions (80/20 rule, normal distributions)
            - Include timestamps for audit trails
            {"- Include historical time-series data (last 12 months)" if include_historical else ""}
            
            For {industry.value} context, make sure:
            - Data follows industry patterns
            - Amounts and scales are realistic
            - Status values match industry norms
            - Terminology is industry-specific
            """
            
            # Define flexible schema based on domain type
            schema = {
                "entity_name": "string",
                "records": [
                    {
                        "id": "number or string",
                        # Additional fields will vary by domain
                    }
                ],
                "metadata": {
                    "total_records": "number",
                    "date_range": "string (if applicable)",
                    "relationships": ["string (descriptions of how this data relates to other entities)"]
                }
            }
            
            domain_data = self.generate_structured_output(
                prompt=prompt,
                output_schema=schema,
                max_tokens=6000
            )
            
            all_data[domain_name] = domain_data
        
        return {
            "domains": all_data,
            "generation_date": datetime.now().isoformat(),
            "total_records": sum(
                len(data.get('records', [])) for data in all_data.values()
            )
        }
    
    def generate_customers(
        self,
        count: int = 100,
        industry: Industry = Industry.SAAS
    ) -> List[Dict[str, Any]]:
        """Generate customer/user data"""
        
        prompt = f"""Generate {count} realistic customer records for a {industry.value} company.
        
        For each customer include:
        - Unique ID
        - Full name (diverse, realistic)
        - Email address
        - Company name (if B2B)
        - Account status (active, trial, churned, etc.)
        - Join date (varied over past 2 years)
        - Revenue/MRR (if applicable)
        - Location (city, country)
        - Industry/segment
        
        Make it realistic:
        - 70% active, 20% trial, 10% churned
        - Revenue follows power law (few high-value, many low-value)
        - Geographic distribution matches global tech hubs
        - Names from diverse backgrounds
        """
        
        schema = {
            "customers": [
                {
                    "id": "string",
                    "name": "string",
                    "email": "string",
                    "company": "string or null",
                    "status": "string",
                    "joined_date": "string (ISO date)",
                    "mrr": "number or null",
                    "location": "string",
                    "segment": "string"
                }
            ]
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            max_tokens=6000
        )
        
        return result.get('customers', [])
    
    def generate_transactions(
        self,
        customer_ids: List[str],
        count: int = 500,
        industry: Industry = Industry.SAAS
    ) -> List[Dict[str, Any]]:
        """Generate transaction/event data"""
        
        prompt = f"""Generate {count} realistic transaction records for a {industry.value} company.
        
        Customer IDs available: {', '.join(customer_ids[:10])}... ({len(customer_ids)} total)
        
        For each transaction include:
        - Transaction ID
        - Customer ID (from the list provided)
        - Transaction type
        - Amount
        - Date/timestamp (last 90 days)
        - Status (completed, pending, failed)
        - Payment method (if applicable)
        - Description
        
        Make it realistic:
        - 90% completed, 8% pending, 2% failed
        - Transaction amounts vary by type
        - Some customers have multiple transactions
        - Timestamp distribution: busiest during business hours weekdays
        - Include refunds/credits occasionally
        """
        
        schema = {
            "transactions": [
                {
                    "id": "string",
                    "customer_id": "string",
                    "type": "string",
                    "amount": "number",
                    "currency": "string",
                    "timestamp": "string (ISO datetime)",
                    "status": "string",
                    "payment_method": "string or null",
                    "description": "string"
                }
            ]
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            max_tokens=6000
        )
        
        return result.get('transactions', [])
    
    def generate_time_series(
        self,
        metric_name: str,
        days: int = 90,
        frequency: str = 'daily'
    ) -> List[Dict[str, Any]]:
        """Generate time-series metric data"""
        
        prompt = f"""Generate realistic time-series data for the metric: {metric_name}
        
        Time period: Last {days} days
        Frequency: {frequency}
        
        Generate data points with:
        - Timestamp
        - Value (realistic for this metric)
        - Optional: breakdown by category/segment
        
        Make it realistic:
        - Show trends (growth, seasonality, or stability)
        - Include weekly patterns (weekday vs weekend differences)
        - Add realistic variance/noise
        - Show any expected seasonal patterns
        - Include a few anomalies or spikes
        """
        
        schema = {
            "metric_name": "string",
            "unit": "string",
            "data_points": [
                {
                    "timestamp": "string (ISO datetime)",
                    "value": "number",
                    "breakdown": "object or null"
                }
            ],
            "summary": {
                "min": "number",
                "max": "number",
                "avg": "number",
                "trend": "string (increasing/decreasing/stable)"
            }
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            max_tokens=6000
        )
        
        return result.get('data_points', [])
    
    def generate_database_seed_sql(
        self,
        schema: Dict[str, Any],
        record_count: int = 100
    ) -> str:
        """Generate SQL INSERT statements for database seeding"""
        
        prompt = f"""Generate SQL INSERT statements to seed a database with {record_count} records.
        
        Database schema:
        {schema}
        
        Generate:
        1. INSERT statements with realistic data
        2. Respect foreign key relationships
        3. Include variety in the data
        4. Use appropriate SQL syntax (PostgreSQL)
        5. Include comments explaining key relationships
        
        Make the data realistic and internally consistent.
        """
        
        return self.generate_text(
            prompt=prompt,
            max_tokens=6000
        )
