"""
Example: Creating and testing a complete simulation
"""

from simulator.orchestrator import SimulationOrchestrator
from simulator.runtime import SimulationRuntime
from simulator.testing.test_runner import TestRunner


def main():
    """Example workflow"""
    
    # Initialize components
    orchestrator = SimulationOrchestrator()
    runtime = SimulationRuntime()
    test_runner = TestRunner()
    
    simulation_name = "example-saas-company"
    
    print("=" * 60)
    print("Organization Simulator - Example Workflow")
    print("=" * 60)
    
    # 1. Create simulation
    print("\n1. Creating simulation...")
    sim_path = orchestrator.create_simulation(
        name=simulation_name,
        template="saas-startup",
        size="small",
        industry="saas"
    )
    print(f"   ✓ Created at: {sim_path}")
    
    # 2. Start simulation
    print("\n2. Starting simulation...")
    runtime.start_simulation(simulation_name, detached=True)
    print("   ✓ Simulation is running")
    
    # 3. Get simulation info
    print("\n3. Simulation info:")
    info = runtime.get_simulation_info(simulation_name)
    print(f"   Template: {info['template']}")
    print(f"   Status: {info['status']}")
    print(f"   Size: {info['size']}")
    print(f"   Employees: {info['employee_count']}")
    print(f"   Departments: {len(info['departments'])}")
    
    # 4. Run tests
    print("\n4. Running tests...")
    results = test_runner.run_tests(
        simulation_name=simulation_name,
        agent_type="customer-experience",
        generate_report=True
    )
    print(f"   Tests: {results['total']}")
    print(f"   Passed: {results['passed']}")
    print(f"   Failed: {results['failed']}")
    print(f"   Report: {results.get('report_path', 'N/A')}")
    
    # 5. Stop simulation
    print("\n5. Stopping simulation...")
    runtime.stop_simulation(simulation_name)
    print("   ✓ Simulation stopped")
    
    # 6. Clean up (optional)
    cleanup = input("\n6. Delete simulation? (y/N): ")
    if cleanup.lower() == 'y':
        runtime.delete_simulation(simulation_name)
        print("   ✓ Simulation deleted")
    else:
        print("   Simulation preserved")
    
    print("\n" + "=" * 60)
    print("Example complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
