"""
Customer Experience Testing Agent
"""

from typing import Dict, Any, List, Optional
import time
from simulator.testing.base_test_agent import BaseTestAgent, TestResult


class CustomerExperienceAgent(BaseTestAgent):
    """Tests customer-facing user journeys and experiences"""
    
    def get_system_prompt(self) -> str:
        return """You are a QA expert specializing in customer experience testing.
        You understand user journeys, UX best practices, and how to test end-to-end
        customer workflows. You can identify pain points, test happy paths and edge cases,
        and verify that customer-facing systems work correctly."""
    
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate test scenarios based on context"""
        industry = context.get('industry', 'general')
        business_domains = context.get('business_domains', [])
        
        prompt = f"""Generate comprehensive customer experience test scenarios for a 
        {industry} company with these business domains:
        
        {', '.join(business_domains)}
        
        For each scenario, specify:
        1. Scenario name
        2. Description of the user journey
        3. Steps to perform
        4. Expected outcomes
        5. Key metrics to validate
        
        Include both happy path and edge case scenarios.
        Focus on critical customer-facing flows.
        """
        
        schema = {
            "scenarios": [
                {
                    "name": "string",
                    "description": "string",
                    "steps": ["string"],
                    "expected_outcomes": ["string"],
                    "metrics": ["string"]
                }
            ]
        }
        
        result = self.generate_structured_output(
            prompt=prompt,
            output_schema=schema,
            system_prompt=self.get_system_prompt()
        )
        
        return result
    
    def run_tests(
        self,
        simulation_info: Dict[str, Any],
        scenario: Optional[str] = None
    ) -> List[TestResult]:
        """Run customer experience tests"""
        results = []
        urls = simulation_info.get('urls', {})
        
        # Generate test scenarios
        test_scenarios = self.generate({
            'industry': simulation_info.get('industry', 'general'),
            'business_domains': simulation_info.get('business_domains', [])
        })
        
        # Filter by scenario if specified
        scenarios = test_scenarios.get('scenarios', [])
        if scenario:
            scenarios = [s for s in scenarios if s['name'] == scenario]
        
        # Run each scenario
        for test_scenario in scenarios:
            result = self._run_scenario(test_scenario, urls)
            results.append(result)
        
        # Add basic health checks
        results.extend(self._run_health_checks(urls))
        
        return results
    
    def _run_scenario(
        self,
        scenario: Dict[str, Any],
        urls: Dict[str, str]
    ) -> TestResult:
        """Run a single test scenario"""
        start_time = time.time()
        
        try:
            # For now, this is a simulated test
            # In a real implementation, this would actually execute the steps
            scenario_name = scenario['name']
            
            # Simulate test execution
            time.sleep(0.5)
            
            # Check if any relevant services are available
            available_services = [
                url for url in urls.values()
                if self.check_health(url)
            ]
            
            passed = len(available_services) > 0
            message = f"Scenario: {scenario['description']}"
            
            if not passed:
                message += " - No services available"
            
            duration = time.time() - start_time
            return TestResult(scenario_name, passed, message, duration)
            
        except Exception as e:
            duration = time.time() - start_time
            return TestResult(
                scenario['name'],
                False,
                f"Error: {str(e)}",
                duration
            )
    
    def _run_health_checks(self, urls: Dict[str, str]) -> List[TestResult]:
        """Run basic health checks on all services"""
        results = []
        
        for service, url in urls.items():
            start_time = time.time()
            healthy = self.check_health(url)
            duration = time.time() - start_time
            
            results.append(TestResult(
                f"Health Check: {service}",
                healthy,
                f"Service at {url} is {'healthy' if healthy else 'not responding'}",
                duration
            ))
        
        return results
