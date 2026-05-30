"""
Integration Test Agent - Tests API endpoints and service integration
"""

from typing import Dict, Any, List
import requests
import json
from simulator.testing.base_test_agent import BaseTestAgent


class IntegrationAgent(BaseTestAgent):
    """Tests API integration and endpoint functionality"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert integration testing agent.
        
Your responsibilities:
- Test API endpoints
- Validate request/response formats
- Check service connectivity
- Test database integration
- Verify caching behavior
- Test error handling
- Check authentication flows

Generate comprehensive integration test scenarios."""
    
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate method required by BaseTestAgent"""
        # Integration agent uses run_tests instead
        return {}

    def run_tests(self, simulation_name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Run integration tests against the simulation"""
        results = {
            'simulation': simulation_name,
            'test_type': 'integration',
            'tests': [],
            'summary': {'total': 0, 'passed': 0, 'failed': 0, 'skipped': 0}
        }
        
        # Get API base URL
        api_url = config.get('api_url', 'http://localhost:8000')
        
        # Test 1: Health Check
        results['tests'].append(self._test_health_check(api_url))
        
        # Test 2: API Root
        results['tests'].append(self._test_api_root(api_url))
        
        # Test 3: API Documentation
        results['tests'].append(self._test_api_docs(api_url))
        
        # Test 4: CRUD Operations
        results['tests'].extend(self._test_crud_operations(api_url))
        
        # Test 5: Database Connectivity
        results['tests'].append(self._test_database_connectivity(simulation_name))
        
        # Test 6: Redis Connectivity
        results['tests'].append(self._test_redis_connectivity(simulation_name))
        
        # Calculate summary
        for test in results['tests']:
            results['summary']['total'] += 1
            if test['status'] == 'passed':
                results['summary']['passed'] += 1
            elif test['status'] == 'failed':
                results['summary']['failed'] += 1
            else:
                results['summary']['skipped'] += 1
        
        return results
    
    def _test_health_check(self, api_url: str) -> Dict[str, Any]:
        """Test health check endpoint"""
        try:
            response = requests.get(f"{api_url}/health", timeout=5)
            data = response.json()
            
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            assert 'status' in data, "Missing 'status' field"
            assert data['status'] == 'healthy', f"Expected 'healthy', got {data['status']}"
            
            return {
                'name': 'Health Check Endpoint',
                'status': 'passed',
                'message': 'Health check returned healthy status',
                'details': data
            }
        except Exception as e:
            return {
                'name': 'Health Check Endpoint',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_api_root(self, api_url: str) -> Dict[str, Any]:
        """Test API root endpoint"""
        try:
            response = requests.get(f"{api_url}/", timeout=5)
            data = response.json()
            
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            assert 'service' in data, "Missing 'service' field"
            assert 'endpoints' in data, "Missing 'endpoints' field"
            
            return {
                'name': 'API Root Endpoint',
                'status': 'passed',
                'message': 'API root returned service information',
                'details': data
            }
        except Exception as e:
            return {
                'name': 'API Root Endpoint',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_api_docs(self, api_url: str) -> Dict[str, Any]:
        """Test API documentation endpoint"""
        try:
            response = requests.get(f"{api_url}/docs", timeout=5)
            
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            assert 'swagger' in response.text.lower() or 'redoc' in response.text.lower(), \
                "API docs page not found"
            
            return {
                'name': 'API Documentation',
                'status': 'passed',
                'message': 'API documentation is accessible',
                'details': {'url': f"{api_url}/docs"}
            }
        except Exception as e:
            return {
                'name': 'API Documentation',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_crud_operations(self, api_url: str) -> List[Dict[str, Any]]:
        """Test CRUD operations"""
        tests = []
        
        # Get root to find available endpoints
        try:
            response = requests.get(f"{api_url}/", timeout=5)
            endpoints = response.json().get('endpoints', {})
            
            # Find the first data endpoint (not health or docs)
            data_endpoint = None
            for key, value in endpoints.items():
                if key not in ['health', 'docs']:
                    data_endpoint = value
                    break
            
            if not data_endpoint:
                return [{
                    'name': 'CRUD Operations',
                    'status': 'skipped',
                    'message': 'No data endpoints found',
                    'details': {}
                }]
            
            # Test CREATE
            create_test = self._test_create(api_url, data_endpoint)
            tests.append(create_test)
            
            if create_test['status'] == 'passed':
                item_id = create_test['details'].get('id')
                
                # Test READ
                tests.append(self._test_read(api_url, data_endpoint, item_id))
                
                # Test UPDATE
                tests.append(self._test_update(api_url, data_endpoint, item_id))
                
                # Test DELETE
                tests.append(self._test_delete(api_url, data_endpoint, item_id))
        
        except Exception as e:
            tests.append({
                'name': 'CRUD Operations',
                'status': 'failed',
                'message': f"CRUD test setup failed: {str(e)}",
                'details': {}
            })
        
        return tests
    
    def _test_create(self, api_url: str, endpoint: str) -> Dict[str, Any]:
        """Test CREATE operation"""
        try:
            payload = {
                'name': 'Integration Test Item',
                'description': 'Created by IntegrationAgent'
            }
            response = requests.post(f"{api_url}{endpoint}", json=payload, timeout=5)
            data = response.json()
            
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            assert 'id' in data, "Missing 'id' field in response"
            assert data['name'] == payload['name'], "Name mismatch"
            
            return {
                'name': 'CREATE Operation',
                'status': 'passed',
                'message': f'Successfully created item with ID {data["id"]}',
                'details': data
            }
        except Exception as e:
            return {
                'name': 'CREATE Operation',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_read(self, api_url: str, endpoint: str, item_id: int) -> Dict[str, Any]:
        """Test READ operation"""
        try:
            response = requests.get(f"{api_url}{endpoint}/{item_id}", timeout=5)
            data = response.json()
            
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            assert data['id'] == item_id, f"Expected ID {item_id}, got {data['id']}"
            
            return {
                'name': 'READ Operation',
                'status': 'passed',
                'message': f'Successfully retrieved item {item_id}',
                'details': data
            }
        except Exception as e:
            return {
                'name': 'READ Operation',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_update(self, api_url: str, endpoint: str, item_id: int) -> Dict[str, Any]:
        """Test UPDATE operation"""
        try:
            payload = {
                'name': 'Updated Integration Test Item',
                'description': 'Updated by IntegrationAgent'
            }
            response = requests.put(f"{api_url}{endpoint}/{item_id}", json=payload, timeout=5)
            data = response.json()
            
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            assert data['name'] == payload['name'], "Name not updated"
            
            return {
                'name': 'UPDATE Operation',
                'status': 'passed',
                'message': f'Successfully updated item {item_id}',
                'details': data
            }
        except Exception as e:
            return {
                'name': 'UPDATE Operation',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_delete(self, api_url: str, endpoint: str, item_id: int) -> Dict[str, Any]:
        """Test DELETE operation"""
        try:
            response = requests.delete(f"{api_url}{endpoint}/{item_id}", timeout=5)
            
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            
            # Verify item is deleted
            check_response = requests.get(f"{api_url}{endpoint}/{item_id}", timeout=5)
            assert check_response.status_code == 404, "Item still exists after delete"
            
            return {
                'name': 'DELETE Operation',
                'status': 'passed',
                'message': f'Successfully deleted item {item_id}',
                'details': {}
            }
        except Exception as e:
            return {
                'name': 'DELETE Operation',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_database_connectivity(self, simulation_name: str) -> Dict[str, Any]:
        """Test database connectivity"""
        try:
            import subprocess
            result = subprocess.run(
                ['docker', 'exec', f'{simulation_name}-postgres', 'psql', '-U', 'postgres', '-d', 'simdb', '-c', 'SELECT 1;'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            assert result.returncode == 0, f"Database query failed: {result.stderr}"
            
            return {
                'name': 'Database Connectivity',
                'status': 'passed',
                'message': 'PostgreSQL is accessible and responsive',
                'details': {'database': 'simdb'}
            }
        except Exception as e:
            return {
                'name': 'Database Connectivity',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_redis_connectivity(self, simulation_name: str) -> Dict[str, Any]:
        """Test Redis connectivity"""
        try:
            import subprocess
            result = subprocess.run(
                ['docker', 'exec', f'{simulation_name}-redis', 'redis-cli', '-a', 'simpassword', 'PING'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            assert 'PONG' in result.stdout, f"Redis did not respond with PONG: {result.stdout}"
            
            return {
                'name': 'Redis Connectivity',
                'status': 'passed',
                'message': 'Redis is accessible and responsive',
                'details': {}
            }
        except Exception as e:
            return {
                'name': 'Redis Connectivity',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
