"""
Performance Test Agent - Load and stress testing for simulations
"""

from typing import Dict, Any, List
import requests
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from simulator.testing.base_test_agent import BaseTestAgent


class PerformanceAgent(BaseTestAgent):
    """Tests performance, load, and stress characteristics"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert performance testing agent.
        
Your responsibilities:
- Load testing with concurrent requests
- Stress testing under high load
- Response time analysis
- Throughput measurement
- Resource utilization monitoring
- Bottleneck identification

Generate comprehensive performance test scenarios."""
    
    def generate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate method required by BaseTestAgent"""
        # Performance agent uses run_tests instead
        return {}

    def run_tests(self, simulation_name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Run performance tests against the simulation"""
        results = {
            'simulation': simulation_name,
            'test_type': 'performance',
            'tests': [],
            'summary': {'total': 0, 'passed': 0, 'failed': 0}
        }
        
        api_url = config.get('api_url', 'http://localhost:8000')
        
        # Test 1: Baseline Response Time
        results['tests'].append(self._test_baseline_response_time(api_url))
        
        # Test 2: Load Test (moderate concurrent requests)
        results['tests'].append(self._test_load(api_url, concurrent=10, requests_total=100))
        
        # Test 3: Stress Test (high concurrent requests)
        results['tests'].append(self._test_load(api_url, concurrent=50, requests_total=200))
        
        # Test 4: Sustained Load Test
        results['tests'].append(self._test_sustained_load(api_url, duration=10, requests_per_sec=5))
        
        # Test 5: Spike Test
        results['tests'].append(self._test_spike(api_url))
        
        # Calculate summary
        for test in results['tests']:
            results['summary']['total'] += 1
            if test['status'] == 'passed':
                results['summary']['passed'] += 1
            else:
                results['summary']['failed'] += 1
        
        return results
    
    def _test_baseline_response_time(self, api_url: str) -> Dict[str, Any]:
        """Test baseline response time with single requests"""
        try:
            times = []
            for _ in range(10):
                start = time.time()
                response = requests.get(f"{api_url}/health", timeout=10)
                elapsed = (time.time() - start) * 1000  # Convert to ms
                times.append(elapsed)
                
                if response.status_code != 200:
                    raise Exception(f"Got status {response.status_code}")
            
            avg_time = statistics.mean(times)
            median_time = statistics.median(times)
            min_time = min(times)
            max_time = max(times)
            
            # Pass if average response time is under 500ms
            status = 'passed' if avg_time < 500 else 'failed'
            
            return {
                'name': 'Baseline Response Time',
                'status': status,
                'message': f'Average response time: {avg_time:.2f}ms',
                'details': {
                    'average_ms': round(avg_time, 2),
                    'median_ms': round(median_time, 2),
                    'min_ms': round(min_time, 2),
                    'max_ms': round(max_time, 2),
                    'samples': len(times)
                }
            }
        except Exception as e:
            return {
                'name': 'Baseline Response Time',
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_load(self, api_url: str, concurrent: int, requests_total: int) -> Dict[str, Any]:
        """Test with concurrent requests"""
        test_name = f'Load Test ({concurrent} concurrent, {requests_total} total)'
        
        try:
            times = []
            errors = 0
            
            def make_request():
                try:
                    start = time.time()
                    response = requests.get(f"{api_url}/health", timeout=10)
                    elapsed = (time.time() - start) * 1000
                    return elapsed if response.status_code == 200 else None
                except:
                    return None
            
            start_time = time.time()
            
            with ThreadPoolExecutor(max_workers=concurrent) as executor:
                futures = [executor.submit(make_request) for _ in range(requests_total)]
                
                for future in as_completed(futures):
                    result = future.result()
                    if result is not None:
                        times.append(result)
                    else:
                        errors += 1
            
            total_time = time.time() - start_time
            
            if not times:
                raise Exception("All requests failed")
            
            avg_time = statistics.mean(times)
            p95_time = statistics.quantiles(times, n=20)[18] if len(times) > 20 else max(times)
            throughput = len(times) / total_time
            success_rate = (len(times) / requests_total) * 100
            
            # Pass if success rate > 95% and p95 < 1000ms
            status = 'passed' if success_rate > 95 and p95_time < 1000 else 'failed'
            
            return {
                'name': test_name,
                'status': status,
                'message': f'{success_rate:.1f}% success rate, {throughput:.1f} req/s',
                'details': {
                    'concurrent_users': concurrent,
                    'total_requests': requests_total,
                    'successful': len(times),
                    'failed': errors,
                    'success_rate': round(success_rate, 2),
                    'average_ms': round(avg_time, 2),
                    'p95_ms': round(p95_time, 2),
                    'throughput_req_per_sec': round(throughput, 2),
                    'duration_sec': round(total_time, 2)
                }
            }
        except Exception as e:
            return {
                'name': test_name,
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_sustained_load(self, api_url: str, duration: int, requests_per_sec: int) -> Dict[str, Any]:
        """Test sustained load over time"""
        test_name = f'Sustained Load ({duration}s at {requests_per_sec} req/s)'
        
        try:
            times = []
            errors = 0
            start_time = time.time()
            interval = 1.0 / requests_per_sec
            
            while time.time() - start_time < duration:
                try:
                    req_start = time.time()
                    response = requests.get(f"{api_url}/health", timeout=5)
                    elapsed = (time.time() - req_start) * 1000
                    
                    if response.status_code == 200:
                        times.append(elapsed)
                    else:
                        errors += 1
                except:
                    errors += 1
                
                # Sleep to maintain rate
                sleep_time = interval - (time.time() - req_start)
                if sleep_time > 0:
                    time.sleep(sleep_time)
            
            if not times:
                raise Exception("All requests failed")
            
            avg_time = statistics.mean(times)
            success_rate = (len(times) / (len(times) + errors)) * 100
            
            # Pass if success rate > 98% and avg response < 500ms
            status = 'passed' if success_rate > 98 and avg_time < 500 else 'failed'
            
            return {
                'name': test_name,
                'status': status,
                'message': f'{success_rate:.1f}% success over {duration}s',
                'details': {
                    'duration_sec': duration,
                    'target_rate': requests_per_sec,
                    'successful': len(times),
                    'failed': errors,
                    'success_rate': round(success_rate, 2),
                    'average_ms': round(avg_time, 2)
                }
            }
        except Exception as e:
            return {
                'name': test_name,
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
    
    def _test_spike(self, api_url: str) -> Dict[str, Any]:
        """Test sudden spike in traffic"""
        test_name = 'Spike Test (sudden burst)'
        
        try:
            # Normal load
            normal_times = []
            for _ in range(10):
                start = time.time()
                requests.get(f"{api_url}/health", timeout=10)
                normal_times.append((time.time() - start) * 1000)
                time.sleep(0.1)
            
            baseline = statistics.mean(normal_times)
            
            # Sudden spike
            spike_times = []
            errors = 0
            
            def make_request():
                try:
                    start = time.time()
                    response = requests.get(f"{api_url}/health", timeout=10)
                    elapsed = (time.time() - start) * 1000
                    return elapsed if response.status_code == 200 else None
                except:
                    return None
            
            with ThreadPoolExecutor(max_workers=100) as executor:
                futures = [executor.submit(make_request) for _ in range(100)]
                
                for future in as_completed(futures):
                    result = future.result()
                    if result is not None:
                        spike_times.append(result)
                    else:
                        errors += 1
            
            if not spike_times:
                raise Exception("All spike requests failed")
            
            spike_avg = statistics.mean(spike_times)
            recovery_ratio = spike_avg / baseline
            success_rate = (len(spike_times) / 100) * 100
            
            # Pass if success rate > 90% and recovery ratio < 10
            status = 'passed' if success_rate > 90 and recovery_ratio < 10 else 'failed'
            
            return {
                'name': test_name,
                'status': status,
                'message': f'{success_rate:.1f}% success during spike, {recovery_ratio:.1f}x slower',
                'details': {
                    'baseline_ms': round(baseline, 2),
                    'spike_average_ms': round(spike_avg, 2),
                    'recovery_ratio': round(recovery_ratio, 2),
                    'successful': len(spike_times),
                    'failed': errors,
                    'success_rate': round(success_rate, 2)
                }
            }
        except Exception as e:
            return {
                'name': test_name,
                'status': 'failed',
                'message': str(e),
                'details': {}
            }
