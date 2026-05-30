"""
Main CLI entry point for the simulator
"""

import typer
from rich.console import Console
from pathlib import Path
from typing import Optional
from enum import Enum

app = typer.Typer(
    name="simulator",
    help="Organization Simulator - Generate and test against simulated company environments"
)
console = Console()


class TemplateType(str, Enum):
    SAAS_STARTUP = "saas-startup"
    ENTERPRISE_RETAIL = "enterprise-retail"
    FINANCIAL_SERVICES = "financial-services"
    HEALTHCARE_PROVIDER = "healthcare-provider"
    TECH_COMPANY = "tech-company"
    ECOMMERCE = "ecommerce"


class TestAgent(str, Enum):
    CUSTOMER_EXPERIENCE = "customer-experience"
    AUTHENTICATION = "authentication"
    INTEGRATION = "integration"
    SECURITY = "security"


@app.command()
def create(
    name: str = typer.Argument(..., help="Name of the simulation to create"),
    template: TemplateType = typer.Option(
        TemplateType.SAAS_STARTUP,
        help="Organization template to use"
    ),
    size: Optional[str] = typer.Option(
        None,
        help="Organization size (small/medium/large). If not specified, uses template default"
    ),
    industry: Optional[str] = typer.Option(
        None,
        help="Industry sector. If not specified, uses template default"
    ),
    config: Optional[Path] = typer.Option(
        None,
        help="Path to custom configuration file"
    )
):
    """Create a new organization simulation"""
    from simulator.orchestrator import SimulationOrchestrator
    
    console.print(f"[bold green]Creating simulation: {name}[/bold green]")
    console.print(f"Template: {template.value}")
    
    orchestrator = SimulationOrchestrator()
    
    try:
        simulation_path = orchestrator.create_simulation(
            name=name,
            template=template.value,
            size=size,
            industry=industry,
            config_path=config
        )
        console.print(f"[bold green]✓[/bold green] Simulation created at: {simulation_path}")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error creating simulation: {e}")
        raise typer.Exit(code=1)


@app.command()
def start(
    name: str = typer.Argument(..., help="Name of the simulation to start"),
    detached: bool = typer.Option(True, help="Run in detached mode")
):
    """Start a simulation environment"""
    from simulator.runtime import SimulationRuntime
    
    console.print(f"[bold blue]Starting simulation: {name}[/bold blue]")
    
    runtime = SimulationRuntime()
    
    try:
        runtime.start_simulation(name, detached=detached)
        console.print(f"[bold green]✓[/bold green] Simulation {name} is running")
        
        # Display access information
        info = runtime.get_simulation_info(name)
        console.print("\n[bold]Access URLs:[/bold]")
        for service, url in info.get('urls', {}).items():
            console.print(f"  {service}: {url}")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error starting simulation: {e}")
        raise typer.Exit(code=1)


@app.command()
def stop(
    name: str = typer.Argument(..., help="Name of the simulation to stop")
):
    """Stop a running simulation"""
    from simulator.runtime import SimulationRuntime
    
    console.print(f"[bold yellow]Stopping simulation: {name}[/bold yellow]")
    
    runtime = SimulationRuntime()
    
    try:
        runtime.stop_simulation(name)
        console.print(f"[bold green]✓[/bold green] Simulation {name} stopped")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error stopping simulation: {e}")
        raise typer.Exit(code=1)


@app.command()
def delete(
    name: str = typer.Argument(..., help="Name of the simulation to delete"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation")
):
    """Delete a simulation permanently"""
    from simulator.runtime import SimulationRuntime
    
    if not force:
        confirm = typer.confirm(f"Are you sure you want to delete simulation '{name}'?")
        if not confirm:
            console.print("[yellow]Deletion cancelled[/yellow]")
            raise typer.Exit(code=0)
    
    console.print(f"[bold red]Deleting simulation: {name}[/bold red]")
    
    runtime = SimulationRuntime()
    
    try:
        runtime.delete_simulation(name)
        console.print(f"[bold green]✓[/bold green] Simulation {name} deleted")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error deleting simulation: {e}")
        raise typer.Exit(code=1)


@app.command()
def list():
    """List all simulations"""
    from simulator.runtime import SimulationRuntime
    
    runtime = SimulationRuntime()
    simulations = runtime.list_simulations()
    
    if not simulations:
        console.print("[yellow]No simulations found[/yellow]")
        return
    
    console.print("[bold]Simulations:[/bold]\n")
    for sim in simulations:
        status_color = "green" if sim['status'] == 'running' else "gray"
        console.print(f"  [{status_color}]●[/{status_color}] {sim['name']} - {sim['template']} ({sim['status']})")


@app.command()
def test(
    name: str = typer.Argument(..., help="Name of the simulation to test"),
    agent: TestAgent = typer.Option(
        TestAgent.CUSTOMER_EXPERIENCE,
        help="Testing agent to use"
    ),
    scenario: Optional[str] = typer.Option(
        None,
        help="Specific test scenario to run"
    ),
    report: bool = typer.Option(
        True,
        help="Generate test report"
    )
):
    """Run tests against a simulation"""
    from simulator.testing.test_runner import TestRunner
    
    console.print(f"[bold blue]Testing simulation: {name}[/bold blue]")
    console.print(f"Agent: {agent.value}")
    
    runner = TestRunner()
    
    try:
        results = runner.run_tests(
            simulation_name=name,
            agent_type=agent.value,
            scenario=scenario,
            generate_report=report
        )
        
        console.print(f"\n[bold]Test Results:[/bold]")
        console.print(f"  Passed: [green]{results['passed']}[/green]")
        console.print(f"  Failed: [red]{results['failed']}[/red]")
        console.print(f"  Duration: {results['duration']:.2f}s")
        
        if report and results.get('report_path'):
            console.print(f"\n[bold]Report saved to:[/bold] {results['report_path']}")
            
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error running tests: {e}")
        raise typer.Exit(code=1)


@app.command()
def info(
    name: str = typer.Argument(..., help="Name of the simulation")
):
    """Show detailed information about a simulation"""
    from simulator.runtime import SimulationRuntime
    
    runtime = SimulationRuntime()
    
    try:
        info = runtime.get_simulation_info(name)
        
        console.print(f"\n[bold]Simulation: {name}[/bold]\n")
        console.print(f"Template: {info['template']}")
        console.print(f"Status: {info['status']}")
        console.print(f"Created: {info['created_at']}")
        console.print(f"Size: {info['size']}")
        console.print(f"Industry: {info['industry']}")
        
        console.print(f"\n[bold]Tech Stack:[/bold]")
        for component, tech in info.get('tech_stack', {}).items():
            console.print(f"  {component}: {tech}")
        
        console.print(f"\n[bold]Departments:[/bold]")
        for dept in info.get('departments', []):
            console.print(f"  • {dept}")
            
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error getting simulation info: {e}")
        raise typer.Exit(code=1)


@app.command()
def monitor(
    name: str = typer.Argument(..., help="Name of the simulation"),
    watch: bool = typer.Option(False, "--watch", "-w", help="Continuously monitor (refresh every 2s)")
):
    """Monitor simulation resource usage and health"""
    from simulator.monitor import SimulationMonitor
    import time
    
    monitor = SimulationMonitor()
    
    try:
        while True:
            if watch:
                console.clear()
            
            console.print(f"\n[bold]Monitoring: {name}[/bold]\n")
            
            stats = monitor.get_simulation_stats(name)
            
            if stats['status'] != 'running':
                console.print(f"[yellow]{stats.get('message', 'Simulation not running')}[/yellow]")
                break
            
            console.print(f"[bold]Containers:[/bold] {stats['container_count']}")
            console.print()
            
            # Container details
            for container in stats['containers']:
                console.print(f"[bold cyan]{container['name']}[/bold cyan]")
                console.print(f"  Image: {container['image']}")
                console.print(f"  CPU: {container['cpu_percent']}%")
                console.print(f"  Memory: {container['memory_usage_mb']:.1f}MB / {container['memory_limit_mb']:.1f}MB ({container['memory_percent']:.1f}%)")
                console.print(f"  Network: ↓ {container['network_rx_mb']:.2f}MB ↑ {container['network_tx_mb']:.2f}MB")
                console.print()
            
            # Totals
            console.print("[bold]Totals:[/bold]")
            console.print(f"  CPU: {stats['totals']['cpu_percent']}%")
            console.print(f"  Memory: {stats['totals']['memory_mb']:.1f}MB")
            console.print(f"  Network: ↓ {stats['totals']['network_rx_mb']:.2f}MB ↑ {stats['totals']['network_tx_mb']:.2f}MB")
            
            if not watch:
                break
            
            time.sleep(2)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Monitoring stopped[/yellow]")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error monitoring: {e}")
        raise typer.Exit(code=1)


@app.command()
def perf(
    name: str = typer.Argument(..., help="Name of the simulation"),
    duration: int = typer.Option(30, help="Test duration in seconds"),
    concurrent: int = typer.Option(10, help="Concurrent requests")
):
    """Run performance tests against simulation"""
    from agents.test.performance_agent import PerformanceAgent
    import json
    
    console.print(f"\n[bold blue]Performance Testing: {name}[/bold blue]")
    console.print(f"Duration: {duration}s, Concurrent: {concurrent}\n")
    
    try:
        agent = PerformanceAgent()
        results = agent.run_tests(name, {'api_url': 'http://localhost:8000'})
        
        console.print("[bold]Test Results:[/bold]\n")
        
        for test in results['tests']:
            status_icon = "✓" if test['status'] == 'passed' else "✗"
            status_color = "green" if test['status'] == 'passed' else "red"
            
            console.print(f"[{status_color}]{status_icon}[/{status_color}] {test['name']}")
            console.print(f"  {test['message']}")
            
            if test.get('details'):
                for key, value in test['details'].items():
                    console.print(f"    {key}: {value}")
            console.print()
        
        console.print(f"\n[bold]Summary:[/bold]")
        console.print(f"  Total: {results['summary']['total']}")
        console.print(f"  Passed: [green]{results['summary']['passed']}[/green]")
        console.print(f"  Failed: [red]{results['summary']['failed']}[/red]")
        
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error running performance tests: {e}")
        raise typer.Exit(code=1)


@app.command()
def clone(
    source: str = typer.Argument(..., help="Source simulation name"),
    name: str = typer.Argument(..., help="New simulation name"),
    scale: float = typer.Option(1.0, help="Scale factor for organization size")
):
    """Clone an existing simulation"""
    from simulator.orchestrator import SimulationOrchestrator
    
    console.print(f"[bold blue]Cloning simulation: {source} → {name}[/bold blue]")
    if scale != 1.0:
        console.print(f"Scale factor: {scale}x")
    
    try:
        orchestrator = SimulationOrchestrator()
        new_path = orchestrator.clone_simulation(source, name, scale)
        console.print(f"[bold green]✓[/bold green] Cloned to: {new_path}")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error cloning simulation: {e}")
        raise typer.Exit(code=1)


@app.command()
def export(
    name: str = typer.Argument(..., help="Simulation name"),
    output: str = typer.Option(".", help="Output directory")
):
    """Export simulation to a portable archive"""
    from simulator.orchestrator import SimulationOrchestrator
    from pathlib import Path
    
    console.print(f"[bold blue]Exporting simulation: {name}[/bold blue]")
    
    try:
        orchestrator = SimulationOrchestrator()
        export_file = orchestrator.export_simulation(name, Path(output))
        console.print(f"[bold green]✓[/bold green] Exported to: {export_file}")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error exporting simulation: {e}")
        raise typer.Exit(code=1)


@app.command()
def dashboard(
    port: int = typer.Option(8080, help="Port for the dashboard server"),
    dev: bool = typer.Option(False, help="Run in development mode with frontend")
):
    """Start the web dashboard for visual control"""
    import subprocess
    import sys
    from pathlib import Path
    
    dashboard_dir = Path(__file__).parent.parent / "dashboard"
    
    if not dashboard_dir.exists():
        console.print("[bold red]✗[/bold red] Dashboard directory not found")
        raise typer.Exit(code=1)
    
    console.print("[bold green]🚀 Starting Organization Simulator Dashboard...[/bold green]")
    console.print(f"   Backend API: [cyan]http://localhost:{port}[/cyan]")
    console.print(f"   Frontend UI: [cyan]http://localhost:3000[/cyan]")
    console.print()
    
    try:
        # Start backend server
        server_file = dashboard_dir / "server.py"
        backend_cmd = [sys.executable, str(server_file)]
        
        console.print("Starting backend server...")
        backend_process = subprocess.Popen(
            backend_cmd,
            cwd=str(Path.cwd())
        )
        
        # Info about frontend
        if dev:
            console.print("\n[yellow]To start the frontend:[/yellow]")
            console.print("  cd dashboard && npm install && npm start")
        
        console.print("\n[bold green]✓ Dashboard backend is running![/bold green]")
        console.print("  Press [bold]Ctrl+C[/bold] to stop")
        console.print()
        
        # Keep running
        backend_process.wait()
        
    except KeyboardInterrupt:
        console.print("\n\n[bold green]✓[/bold green] Dashboard stopped")
        backend_process.terminate()
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error starting dashboard: {e}")
        raise typer.Exit(code=1)


def main():
    app()


if __name__ == "__main__":
    main()
