# Contributing to Organization Simulator

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/yourusername/simulator.git
   cd simulator
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -e ".[dev]"  # Install dev dependencies
   ```

4. **Set up pre-commit hooks** (optional)
   ```bash
   pip install pre-commit
   pre-commit install
   ```

## Project Structure

```
Simulator/
├── simulator/          # Core framework (never deleted)
│   ├── core/          # Core models and config
│   ├── testing/       # Testing framework
│   ├── orchestrator.py # Simulation creation
│   └── runtime.py     # Lifecycle management
├── agents/            # AI generation agents (persistent)
├── templates/         # Organization templates (persistent)
├── simulations/       # Generated simulations (ephemeral)
└── examples/          # Example scripts
```

## How to Contribute

### Adding a New Template

1. Create a new directory in `templates/`
2. Add a `config.yaml` file
3. Document the template in `templates/README.md`

Example:
```yaml
name: my-template
description: My custom organization type
size: medium
industry: saas
employee_count: 200
architecture: microservices
cloud_provider: AWS
```

### Adding a New Generation Agent

1. Create a new file in `agents/` (e.g., `my_agent.py`)
2. Extend `BaseAgent`
3. Implement required methods:
   - `get_system_prompt()`: Return the system prompt
   - `generate(context)`: Generate content based on context

Example:
```python
from agents.base_agent import BaseAgent

class MyAgent(BaseAgent):
    def get_system_prompt(self):
        return "You are an expert in..."
    
    def generate(self, context):
        # Your generation logic
        pass
```

4. Add to orchestrator if needed
5. Write tests

### Adding a New Testing Agent

1. Create a new file in `simulator/testing/` (e.g., `my_test_agent.py`)
2. Extend `BaseTestAgent`
3. Implement:
   - `get_system_prompt()`: Return the system prompt
   - `run_tests(simulation_info, scenario)`: Run tests
   - `generate(context)`: Generate test scenarios (optional)

Example:
```python
from simulator.testing.base_test_agent import BaseTestAgent, TestResult

class MyTestAgent(BaseTestAgent):
    def get_system_prompt(self):
        return "You are a testing expert..."
    
    def run_tests(self, simulation_info, scenario=None):
        results = []
        # Your test logic
        return results
```

4. Register in `TestRunner`
5. Write tests

### Improving Documentation

Documentation improvements are always welcome:
- Fix typos or unclear explanations
- Add examples
- Improve API documentation
- Add tutorials

### Reporting Bugs

When reporting bugs, please include:
- Python version
- OS and version
- Docker version
- Steps to reproduce
- Expected vs actual behavior
- Error messages and stack traces
- Relevant configuration

### Suggesting Features

Feature suggestions are welcome! Please:
- Check if it's already been suggested
- Describe the use case
- Explain expected behavior
- Consider implementation complexity

## Code Style

- Follow PEP 8
- Use type hints where appropriate
- Write docstrings for public APIs
- Keep functions focused and small
- Use meaningful variable names

Format code with:
```bash
black .
ruff check .
```

## Testing

Write tests for new features:
```bash
pytest tests/
```

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make your changes
3. Write/update tests
4. Update documentation
5. Run tests and linting
6. Commit with clear messages
7. Push and create a pull request

### Commit Messages

Use clear, descriptive commit messages:
```
Add support for custom data generators

- Implement DataGeneratorAgent
- Add sample data generation
- Update documentation
- Add tests
```

## Code Review

All submissions require review. We look for:
- Code quality and style
- Test coverage
- Documentation
- Backward compatibility
- Security considerations

## Release Process

Releases follow semantic versioning:
- MAJOR: Breaking changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes

## Questions?

- Open an issue for questions
- Join discussions
- Check existing documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
