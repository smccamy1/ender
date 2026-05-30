"""
Test Runner - Coordinates test execution
"""

from pathlib import Path
from typing import Dict, Any, Optional, List
import json
import time
from datetime import datetime

from simulator.core.config import Config
from simulator.runtime import SimulationRuntime
from simulator.testing.customer_experience_agent import CustomerExperienceAgent
from simulator.testing.auth_agent import AuthenticationAgent


class TestRunner:
    """Runs tests against simulations"""
    
    def __init__(self):
        self.runtime = SimulationRuntime()
        self.agents = {
            'customer-experience': CustomerExperienceAgent,
            'authentication': AuthenticationAgent,
        }
    
    def run_tests(
        self,
        simulation_name: str,
        agent_type: str,
        scenario: Optional[str] = None,
        generate_report: bool = True
    ) -> Dict[str, Any]:
        """
        Run tests against a simulation
        
        Args:
            simulation_name: Name of simulation to test
            agent_type: Type of testing agent to use
            scenario: Specific scenario to run (optional)
            generate_report: Whether to generate a test report
        
        Returns:
            Test results summary
        """
        # Get simulation info
        sim_info = self.runtime.get_simulation_info(simulation_name)
        
        # Check if simulation is running
        if sim_info['status'] != 'running':
            raise RuntimeError(
                f"Simulation '{simulation_name}' is not running. "
                f"Start it first with: python -m simulator start {simulation_name}"
            )
        
        # Get test agent
        if agent_type not in self.agents:
            raise ValueError(f"Unknown agent type: {agent_type}. Available: {list(self.agents.keys())}")
        
        agent_class = self.agents[agent_type]
        agent = agent_class()
        
        # Run tests
        start_time = time.time()
        test_results = agent.run_tests(sim_info, scenario)
        duration = time.time() - start_time
        
        # Calculate summary
        passed = sum(1 for r in test_results if r.passed)
        failed = len(test_results) - passed
        
        summary = {
            'simulation': simulation_name,
            'agent': agent_type,
            'scenario': scenario,
            'passed': passed,
            'failed': failed,
            'total': len(test_results),
            'duration': duration,
            'timestamp': datetime.now().isoformat(),
            'results': [
                {
                    'name': r.name,
                    'passed': r.passed,
                    'message': r.message,
                    'duration': r.duration
                }
                for r in test_results
            ]
        }
        
        # Generate report
        if generate_report:
            report_path = self._generate_report(simulation_name, agent_type, summary)
            summary['report_path'] = str(report_path)
        
        return summary
    
    def _generate_report(
        self,
        simulation_name: str,
        agent_type: str,
        summary: Dict[str, Any]
    ) -> Path:
        """Generate test report"""
        # Create reports directory
        reports_dir = Config.get_simulation_dir(simulation_name) / "test-reports"
        reports_dir.mkdir(exist_ok=True)
        
        # Generate report filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = reports_dir / f"{agent_type}_{timestamp}.json"
        
        # Save JSON report
        with open(report_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Generate HTML report
        html_report = self._generate_html_report(summary)
        html_file = reports_dir / f"{agent_type}_{timestamp}.html"
        with open(html_file, 'w') as f:
            f.write(html_report)
        
        return html_file
    
    def _generate_html_report(self, summary: Dict[str, Any]) -> str:
        """Generate HTML test report"""
        passed = summary['passed']
        failed = summary['failed']
        total = summary['total']
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        results_html = []
        for result in summary['results']:
            status_class = 'passed' if result['passed'] else 'failed'
            status_text = '✓ PASSED' if result['passed'] else '✗ FAILED'
            
            results_html.append(f"""
                <div class="test-result {status_class}">
                    <div class="test-name">{result['name']}</div>
                    <div class="test-status">{status_text}</div>
                    <div class="test-message">{result['message']}</div>
                    <div class="test-duration">{result['duration']:.2f}s</div>
                </div>
            """)
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Test Report - {summary['simulation']} - {summary['agent']}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            margin: 0 0 10px 0;
            color: #333;
        }}
        .summary {{
            display: flex;
            gap: 20px;
            margin: 20px 0;
        }}
        .summary-item {{
            flex: 1;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 6px;
            text-align: center;
        }}
        .summary-value {{
            font-size: 36px;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        .summary-label {{
            color: #666;
            font-size: 14px;
        }}
        .passed .summary-value {{ color: #28a745; }}
        .failed .summary-value {{ color: #dc3545; }}
        .total .summary-value {{ color: #007bff; }}
        .test-result {{
            background: white;
            padding: 20px;
            margin-bottom: 10px;
            border-radius: 6px;
            border-left: 4px solid #ddd;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        .test-result.passed {{
            border-left-color: #28a745;
        }}
        .test-result.failed {{
            border-left-color: #dc3545;
        }}
        .test-name {{
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 8px;
        }}
        .test-status {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
            margin-bottom: 8px;
        }}
        .passed .test-status {{
            background: #d4edda;
            color: #155724;
        }}
        .failed .test-status {{
            background: #f8d7da;
            color: #721c24;
        }}
        .test-message {{
            color: #666;
            margin-top: 8px;
        }}
        .test-duration {{
            color: #999;
            font-size: 12px;
            margin-top: 4px;
        }}
        .pass-rate {{
            font-size: 24px;
            font-weight: bold;
            color: {'#28a745' if pass_rate >= 80 else '#ffc107' if pass_rate >= 50 else '#dc3545'};
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Test Report</h1>
        <p><strong>Simulation:</strong> {summary['simulation']}</p>
        <p><strong>Agent:</strong> {summary['agent']}</p>
        <p><strong>Timestamp:</strong> {summary['timestamp']}</p>
        <p><strong>Duration:</strong> {summary['duration']:.2f}s</p>
        <p class="pass-rate">Pass Rate: {pass_rate:.1f}%</p>
    </div>
    
    <div class="summary">
        <div class="summary-item passed">
            <div class="summary-value">{passed}</div>
            <div class="summary-label">Passed</div>
        </div>
        <div class="summary-item failed">
            <div class="summary-value">{failed}</div>
            <div class="summary-label">Failed</div>
        </div>
        <div class="summary-item total">
            <div class="summary-value">{total}</div>
            <div class="summary-label">Total</div>
        </div>
    </div>
    
    <div class="results">
        <h2>Test Results</h2>
        {''.join(results_html)}
    </div>
</body>
</html>
        """
        
        return html
