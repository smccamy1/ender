# Examples

This directory contains example scripts and use cases for the Organization Simulator.

## Available Examples

### 1. Complete Workflow (`complete_workflow.py`)

Demonstrates a full end-to-end workflow:
- Creating a simulation
- Starting it
- Getting info
- Running tests
- Stopping and cleaning up

```bash
python examples/complete_workflow.py
```

### 2. Multiple Simulations

Create and manage multiple simulations simultaneously:

```bash
# Create multiple simulations
python -m simulator create --template saas-startup --name company-a
python -m simulator create --template ecommerce --name company-b
python -m simulator create --template fintech --name company-c

# Start all
python -m simulator start company-a
python -m simulator start company-b
python -m simulator start company-c

# List all running
python -m simulator list

# Test each
python -m simulator test company-a --agent customer-experience
python -m simulator test company-b --agent authentication
python -m simulator test company-c --agent customer-experience
```

### 3. Custom Configuration

Create simulations with custom parameters:

```bash
# Custom size and industry
python -m simulator create \\
  --name custom-tech \\
  --template tech-company \\
  --size large \\
  --industry saas
```

### 4. Continuous Testing

Set up continuous testing against a running simulation:

```bash
# Start simulation
python -m simulator start my-company

# Run different test agents
python -m simulator test my-company --agent customer-experience
python -m simulator test my-company --agent authentication
python -m simulator test my-company --agent integration

# View reports
open simulations/my-company/test-reports/
```

## Use Cases

### Testing SaaS Features

1. Create SaaS simulation
2. Test user onboarding flow
3. Test subscription management
4. Test authentication
5. Test API integrations

### E-commerce Testing

1. Create e-commerce simulation
2. Test product browsing
3. Test cart and checkout
4. Test payment processing
5. Test order fulfillment

### Enterprise Testing

1. Create enterprise simulation
2. Test SSO integration
3. Test role-based access
4. Test complex workflows
5. Test reporting systems

## Writing Custom Tests

You can create custom test scripts:

```python
from simulator.runtime import SimulationRuntime
from simulator.testing.base_test_agent import BaseTestAgent, TestResult

class CustomTestAgent(BaseTestAgent):
    def get_system_prompt(self):
        return "Custom test agent prompt"
    
    def run_tests(self, simulation_info, scenario=None):
        # Your test logic here
        results = []
        # ... perform tests
        return results

# Use it
agent = CustomTestAgent()
runtime = SimulationRuntime()

info = runtime.get_simulation_info("my-simulation")
results = agent.run_tests(info)

for result in results:
    print(f"{result.name}: {'PASSED' if result.passed else 'FAILED'}")
```

## Tips

1. **Start Simple**: Begin with default templates
2. **Iterate**: Modify simulations after creation
3. **Monitor Resources**: Watch Docker resource usage
4. **Clean Up**: Delete simulations when done
5. **Automate**: Create scripts for common workflows
