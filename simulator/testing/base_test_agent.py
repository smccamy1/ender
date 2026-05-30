"""
Base Testing Agent
"""

from abc import abstractmethod
from typing import Dict, Any, List, Optional
from agents.base_agent import BaseAgent
import httpx
import time


class TestResult:
    """Represents a test result"""
    def __init__(self, name: str, passed: bool, message: str = "", duration: float = 0.0):
        self.name = name
        self.passed = passed
        self.message = message
        self.duration = duration
        self.timestamp = time.time()


class BaseTestAgent(BaseAgent):
    """Base class for testing agents"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client = httpx.Client(timeout=30.0)
    
    @abstractmethod
    def run_tests(
        self,
        simulation_info: Dict[str, Any],
        scenario: Optional[str] = None
    ) -> List[TestResult]:
        """Run tests against a simulation. Must be implemented by subclasses."""
        pass
    
    def make_request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> httpx.Response:
        """Make HTTP request with error handling"""
        try:
            return self.client.request(method, url, **kwargs)
        except Exception as e:
            raise RuntimeError(f"Request failed: {e}")
    
    def check_health(self, url: str) -> bool:
        """Check if a service is healthy"""
        try:
            response = self.client.get(f"{url}/health", timeout=5.0)
            return response.status_code == 200
        except:
            return False
    
    def wait_for_service(
        self,
        url: str,
        timeout: int = 60,
        interval: int = 2
    ) -> bool:
        """Wait for a service to become available"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.check_health(url):
                return True
            time.sleep(interval)
        return False
