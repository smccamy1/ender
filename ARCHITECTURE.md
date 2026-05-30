# Architecture Documentation

## System Overview

The Organization Simulator is a full-stack application designed to create, manage, and test realistic company simulations. The architecture follows a modular, service-oriented design with clear separation between the frontend dashboard, backend API, simulation orchestration, and Docker-based services.

## High-Level Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                        User Layer                               │
│                                                                  │
│  Web Browser ──────────> React Dashboard (Port 3000)           │
│                                                                  │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP REST API + WebSocket
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                      API Layer                                  │
│                                                                  │
│  FastAPI Server (Port 8080)                                     │
│  • REST Endpoints                                               │
│  • WebSocket for real-time updates                             │
│  • Request validation & authentication                          │
│                                                                  │
└────────────────────────┬────────────────────────────────────────┘
                         │ Python Function Calls
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                   Orchestration Layer                           │
│                                                                  │
│  Orchestrator (simulator/orchestrator.py)                       │
│  • Simulation lifecycle management                              │
│  • Module coordination                                          │
│  • Docker Compose generation                                   │
│  • State management                                             │
│                                                                  │
└────────────────────────┬────────────────────────────────────────┘
                         │ Module Interface
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                     Module Layer                                │
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │ Security Module  │  │  Future Modules  │                    │
│  │                  │  │                  │                    │
│  │ • Scenarios      │  │                  │                    │
│  │ • Services       │  │                  │                    │
│  │ • Config         │  │                  │                    │
│  └──────────────────┘  └──────────────────┘                    │
│                                                                  │
└────────────────────────┬────────────────────────────────────────┘
                         │ Docker Compose
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                    Container Layer                              │
│                                                                  │
│  Docker Services (Isolated per simulation)                      │
│  • Data Bridge (Port 8090) - REST API                           │
│  • Web App (Port 8081) - Login/Dashboard                       │
│  • WAF (Port 8082) - Security Proxy                            │
│                                                                  │
└────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Dashboard (`dashboard/`)

**Technology**: React 18.2.0, Axios, WebSockets

**Key Features**:
- Real-time updates via WebSocket
- Responsive dark-themed UI
- Service management with toggle switches
- Live container monitoring
- Simulation CRUD operations

### 2. Backend API (`dashboard/server.py`)

**Technology**: FastAPI, Uvicorn, WebSockets

**Key Endpoints**:
- `GET /api/simulations` - List all simulations
- `POST /api/simulations` - Create simulation
- `GET /api/simulations/{name}` - Get simulation config
- `POST /api/simulations/{name}/services/start` - Start Docker services
- `POST /api/simulations/{name}/services/stop` - Stop Docker services
- `GET /api/simulations/{name}/services/status` - Get service status
- `WS /ws` - WebSocket for real-time updates

**Performance Optimizations**:
- File-based state reading (no Docker calls on list)
- Parallel API calls from frontend
- Cached Docker stats (5s TTL)
- Async/await throughout

### 3. Orchestrator (`simulator/orchestrator.py`)

**Responsibilities**:
- Create simulations from templates
- Generate Docker Compose files
- Manage Docker container lifecycle
- Coordinate module interactions
- Track simulation state

### 4. Module System (`simulator/modules/`)

Extensible architecture with base class:

```python
class BaseModule(ABC):
    @abstractmethod
    def get_services(self) -> List[ServiceDefinition]:
        """Return Docker service definitions"""
```

**Security Module** provides:
1. Data Bridge - REST API with JWT auth
2. Web App - Login page and dashboard
3. WAF - Reverse proxy with security controls

### 5. Docker Services

All services run in isolated containers with:
- Automatic image building
- Health checks
- Network isolation
- Volume mounts
- Auto-restart policies

## Data Flow

### Simulation Creation
```
User → Frontend → API → Orchestrator → Generate Config → Save Files
```

### Service Start
```
User Toggle → API → Orchestrator → Generate Compose → Build Images → Start Containers
```

### Real-Time Monitoring
```
WebSocket Connection → Background Task → Docker Stats → Broadcast → Frontend Update
```

## File Structure

```
simulations/{name}/
├── simulation.json       # Configuration
├── docker-compose.yml    # Generated service definitions
└── metadata/            # Org structure, users, tech stack

.simulator/state/
└── {name}.json          # Runtime state
```

## Security

- JWT authentication for APIs
- Rate limiting and IP blocking in WAF
- Network isolation per simulation
- No hardcoded credentials

## Performance

- Caching: 2s for simulation list, 5s for Docker stats
- Async operations throughout
- Parallel API calls from frontend
- File-based state (fast)

## Technology Stack

**Backend**: Python 3.9+, FastAPI, Uvicorn, Pydantic  
**Frontend**: React 18.2.0, Axios, WebSockets  
**Services**: Flask, Gunicorn, PyJWT  
**Infrastructure**: Docker, Docker Compose

---

**Last Updated**: November 26, 2025
