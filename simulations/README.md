# Simulations Directory

This directory contains all generated simulation projects. Each simulation is self-contained and isolated.

## Structure

Each simulation has its own directory with the following structure:

```
simulations/
└── simulation-name/
    ├── simulation.json       # Simulation configuration
    ├── docker-compose.yml    # Docker orchestration
    ├── README.md            # Simulation documentation
    ├── services/            # Service implementations
    ├── data/                # Data schemas and samples
    ├── config/              # Additional configurations
    ├── docs/                # Additional documentation
    └── test-reports/        # Test execution reports
```

## Lifecycle

Simulations are ephemeral and can be easily created, started, stopped, and deleted:

```bash
# Create
python -m simulator create --template saas-startup --name my-company

# Start
python -m simulator start my-company

# Stop
python -m simulator stop my-company

# Delete
python -m simulator delete my-company
```

## Isolation

Each simulation is completely isolated:
- Separate Docker network
- Independent data stores
- Unique port mappings
- Self-contained configuration

This ensures that multiple simulations can run simultaneously without conflicts.

## Preservation

When you delete a simulation, the core framework (agents, templates, core modules) is preserved. You can always recreate the same or similar simulations.
