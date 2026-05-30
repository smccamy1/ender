# Project Split: Full vs Lite Editions

## Overview

The Organization Simulator project has been split into two complementary editions:

### 1. **Organization Simulator (Full Edition)**  
Location: `/Users/stephen/Documents/Code/Simulator`

**Focus**: Realistic infrastructure simulation with Docker containers  
**Use Cases**:
- Security vulnerability testing with real services
- Compliance auditing with actual infrastructure
- Infrastructure stress testing
- Production-like demonstrations

**Key Features**:
- Real Docker containers (webapp, WAF, data-bridge)
- Actual service interactions
- Network simulation
- Real vulnerability scanning
- Container orchestration

### 2. **Organization Simulator - Lite Edition** ✨ NEW  
Location: `/Users/stephen/Documents/Code/OrgSimulator-Lite`

**Focus**: Rapid module development with pure data simulation  
**Use Cases**:
- Prototyping new organizational modules
- Quick iteration on module designs
- Testing module interactions
- Exploring organizational dynamics
- Educational demonstrations

**Key Features**:
- Pure Python simulation (no Docker)
- Fast startup (~2-3 seconds)
- Low resource usage
- Easy module development
- Same dashboard UI

## Why Two Versions?

### The Problem
Docker containerization adds significant overhead:
- **Slow startup**: 30-60 seconds to spin up services
- **Resource intensive**: Multiple containers running
- **Complex development**: Need to manage Docker images
- **Testing friction**: Hard to quickly iterate on new modules

### The Solution
**Lite Edition** removes Docker complexity for rapid development:
- ✅ Test new modules in seconds, not minutes
- ✅ No Docker knowledge required for module development
- ✅ Focus on business logic, not infrastructure
- ✅ Same UI and core concepts as full version

## Development Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                                                               │
│  NEW MODULE IDEA (Marketing, HR, Operations, etc.)          │
│                                                               │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
         ┌─────────────────────────────┐
         │  START IN LITE EDITION      │
         │  - Quick Python prototyping  │
         │  - Test module logic         │
         │  - Validate interactions     │
         └──────────────┬───────────────┘
                        │
                        ▼
         ┌─────────────────────────────┐
         │  MODULE WORKING?             │
         └──────┬─────────────┬─────────┘
                │             │
            ❌ No          ✅ Yes
                │             │
                ▼             ▼
         ┌──────────┐  ┌──────────────────┐
         │  Iterate │  │  Needs Real      │
         │  in Lite │  │  Infrastructure? │
         └──────────┘  └──────┬──────┬────┘
                              │      │
                          ❌ No   ✅ Yes
                              │      │
                              ▼      ▼
                    ┌──────────┐  ┌───────────────┐
                    │  KEEP IN │  │  PORT TO FULL │
                    │   LITE   │  │    EDITION    │
                    │          │  │  - Add Docker │
                    │          │  │  - Add services│
                    └──────────┘  └───────────────┘
```

## Module Comparison

| Module | Full Edition | Lite Edition | Notes |
|--------|-------------|--------------|-------|
| **Security** | ✅ Real scanning | ✅ Simulated | Use full for actual testing |
| **Compliance** | ✅ Real audits | ✅ Simulated | Use full for demonstrations |
| **Financial** | ✅ Both | ✅ Both | Lite sufficient for most cases |
| **Marketing** | ❌ Not yet | ✅ Implemented | Start in lite |
| **HR** | ❌ Not yet | ✅ Implemented | Start in lite |
| **Operations** | ❌ Not yet | ⏳ Coming | Will start in lite |
| **Change Mgmt** | ❌ Not yet | ⏳ Coming | Will start in lite |

## Technical Comparison

### Architecture

**Full Edition:**
```
FastAPI Backend
    ↓
Docker Compose
    ↓
Real Services (webapp, WAF, data-bridge)
    ↓
Actual Network Traffic
```

**Lite Edition:**
```
FastAPI Backend
    ↓
Python Simulator
    ↓
Data Engine (generates realistic data)
    ↓
Pure Data Simulation
```

### Startup Time

| Task | Full | Lite |
|------|------|------|
| Virtual env activation | ~1s | ~1s |
| Dependencies loading | ~2s | ~2s |
| Docker container startup | ~30-60s | ❌ None |
| Service health checks | ~5-10s | ❌ None |
| **Total** | **~40-75s** | **~3s** |

### Resource Usage

| Resource | Full | Lite |
|----------|------|------|
| RAM | ~1-2 GB | ~100-200 MB |
| CPU | High (Docker) | Low (Python) |
| Disk | ~500 MB+ | ~50 MB |
| Network | Docker networks | None |

## File Organization

```
/Users/stephen/Documents/Code/
├── Simulator/                    # FULL EDITION
│   ├── simulator/
│   │   ├── core/
│   │   ├── modules/              # Complex modules + Docker
│   │   ├── services/             # Docker service definitions
│   │   └── docker_compose.py
│   ├── dashboard/                # React UI (shared design)
│   └── [documentation]
│
└── OrgSimulator-Lite/            # LITE EDITION
    ├── simulator/
    │   ├── core/                 # Simplified models
    │   ├── modules/              # Pure Python modules
    │   └── data_engine/          # Data generation
    ├── dashboard/                # React UI (shared design)
    └── [documentation]
```

## Shared Components

Both editions share:
- ✅ Dashboard UI design and components
- ✅ Core simulation concepts and terminology
- ✅ Module architecture patterns
- ✅ Configuration file formats
- ✅ API structure and endpoints
- ✅ Documentation style

## Migration Between Editions

### Lite → Full (Adding Realism)
1. Module logic stays intact
2. Add Docker service definitions
3. Add health check endpoints
4. Add network simulation layer
5. Test with real services

### Full → Lite (Simplifying)
1. Remove Docker dependencies
2. Replace service calls with data generation
3. Simplify to core business logic
4. Test with simulated data

## Current Status

### Full Edition
- ✅ Complete with Security, Compliance, Financial modules
- ✅ Docker services operational
- ✅ Dashboard fully functional
- ✅ Git version control initialized
- ✅ Ready for realistic testing

### Lite Edition
- ✅ Core framework created
- ✅ Marketing module implemented
- ✅ Data generation engine ready
- ⏳ Dashboard needs simplification
- ⏳ Additional modules to be added

## Next Steps

### For Full Edition
1. Continue enhancing Docker-based modules
2. Add more realistic security scenarios
3. Improve container orchestration
4. Focus on infrastructure complexity

### For Lite Edition
1. Add HR module
2. Add Operations module
3. Add Change Management module
4. Simplify dashboard for lite use
5. Add module interaction tests

## When to Use Which?

### Use **Full Edition** when you need:
- Real security testing
- Actual service interactions
- Production-like demonstrations
- Infrastructure validation
- Compliance auditing with real systems

### Use **Lite Edition** when you need:
- Fast module prototyping
- Quick "what-if" scenario testing
- Module interaction validation
- Educational demonstrations
- Organizational dynamics exploration
- Low-overhead development

## Developer Guidelines

### Working on Existing Modules
- **Security, Compliance**: Use Full Edition (needs Docker)
- **Financial**: Use either (currently in both)
- **New modules**: Start in Lite Edition

### Creating New Modules
1. Always start in Lite Edition
2. Get core logic working
3. Test interactions with other modules
4. Only port to Full if realistic services are needed

### Porting Modules
- Keep core business logic identical
- Abstract service interactions in Full Edition
- Use same configuration formats
- Maintain API compatibility

---

**Summary**: Two editions, one vision. Full Edition for realism, Lite Edition for rapid development. Use the right tool for the job! 🚀
