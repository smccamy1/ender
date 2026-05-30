# Organization Simulator

> **A comprehensive platform for generating realistic company simulations with full-stack applications, Docker-based services, and an intuitive management dashboard.**

## 🎯 Overview

The Organization Simulator enables you to create complete, realistic simulated companies with working applications, real Docker services, and comprehensive testing capabilities. Each simulation represents a full organization with employees, tech infrastructure, business domains, and security controls.

### Key Capabilities

- **🏢 Generate** - Create realistic companies with org structures, tech stacks, and business domains
- **🐳 Real Services** - Deploy actual Docker containers (databases, APIs, web apps, security services)
- **🎨 Web Dashboard** - Modern React UI with real-time monitoring and control
- **🔒 Security Module** - Simulate and test security scenarios with real WAF, authentication, and data bridge services
- **📊 Live Monitoring** - Real-time resource usage, container status, and service health
- **🧪 Testing Suite** - Integrated testing agents for validation and performance analysis

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 16+ (for dashboard)
- Docker Desktop (for real services)

### Installation

\`\`\`bash
# Clone the repository
git clone <repository-url>
cd Simulator

# Install Python dependencies
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
pip install -r requirements.txt

# Install dashboard dependencies
cd dashboard
npm install
cd ..
\`\`\`

### Running the Application

\`\`\`bash
# Start the backend server
python -m uvicorn dashboard.server:app --host 0.0.0.0 --port 8080

# In another terminal, start the frontend
cd dashboard
npm start
\`\`\`

Access the dashboard at **http://localhost:3000**

## 📁 Project Structure

\`\`\`
Simulator/
├── dashboard/              # React frontend application
│   ├── src/
│   │   ├── components/    # UI components
│   │   ├── App.js         # Main application
│   │   └── config.js      # API configuration
│   └── package.json
│
├── simulator/              # Core simulator framework
│   ├── modules/           # Modular features
│   │   ├── security/      # Security testing module
│   │   └── base_module.py # Module base class
│   ├── services/          # Docker service implementations
│   │   ├── data_bridge/   # REST API for simulation data
│   │   └── security/      # WAF and web app services
│   ├── orchestrator.py    # Service orchestration
│   ├── generator.py       # Simulation generation
│   └── docker_compose.py  # Docker Compose management
│
├── simulations/            # Generated simulations (gitignored)
│   └── [simulation-name]/
│       ├── simulation.json       # Configuration
│       ├── docker-compose.yml    # Service definitions
│       └── metadata/            # Org structure, users, etc.
│
├── templates/              # Simulation templates
│   ├── saas-startup/
│   ├── community-bank/
│   └── regional-insurance-provider/
│
└── dashboard/server.py    # FastAPI backend server
\`\`\`

## 🏗️ Architecture

\`\`\`
┌─────────────────────────────────────────────────────────────────┐
│                     Web Browser (Port 3000)                      │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              React Dashboard (dashboard/src/)               │ │
│  │  • Simulation Management  • Real-Time Monitoring            │ │
│  │  • Security Controls      • Service Toggle                  │ │
│  └─────────────────────┬──────────────────────────────────────┘ │
└────────────────────────┼─────────────────────────────────────────┘
                         │ HTTP/WebSocket
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              FastAPI Server (dashboard/server.py)                │
│                       Port 8080                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ REST API Endpoints:                                         │ │
│  │  • /api/simulations          • /api/templates               │ │
│  │  • /api/simulations/{name}   • /api/services/start|stop     │ │
│  │  • /ws (WebSocket)          • /api/security/*               │ │
│  └─────────────────────┬──────────────────────────────────────┘ │
└────────────────────────┼─────────────────────────────────────────┘
                         │ Python API
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│            Orchestrator (simulator/orchestrator.py)              │
│  • Simulation lifecycle management                               │
│  • Module coordination                                           │
│  • Docker Compose generation                                     │
│  └─────────────────────┬──────────────────────────────────────┘ │
└────────────────────────┼─────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   Security   │ │   Future     │ │   Future     │
│   Module     │ │   Module     │ │   Module     │
│              │ │              │ │              │
│ • Scenarios  │ │              │ │              │
│ • Controls   │ │              │ │              │
│ • Services   │ │              │ │              │
└──────┬───────┘ └──────────────┘ └──────────────┘
       │
       │ Docker Compose
       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Docker Services                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Data Bridge  │  │   Web App    │  │     WAF      │          │
│  │              │  │              │  │              │          │
│  │  Port 8090   │  │  Port 8081   │  │  Port 8082   │          │
│  │  Flask API   │  │  Login Page  │  │  Proxy +     │          │
│  │  JWT Auth    │  │  Dashboard   │  │  Security    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
\`\`\`

## ✨ Features

### 🎨 Modern Web Dashboard

- **Visual Management** - Create, start, stop, and delete simulations with one click
- **Real-Time Monitoring** - Live container stats (CPU, memory, network)
- **Security Controls** - Toggle between simulated and real Docker services
- **Service Management** - View running containers with health status and quick actions
- **Responsive UI** - Dark theme with smooth animations and intuitive layout

### 🔒 Security Module

The Security module provides comprehensive security testing capabilities with both simulated and real service modes:

**Real Services Mode:**
- **WAF (Port 8082)** - Web Application Firewall with rate limiting, bot detection, SQL injection protection
- **Web App (Port 8081)** - Login page and dashboard for attack testing
- **Data Bridge (Port 8090)** - REST API with JWT authentication and user management

**Simulated Mode:**
- Identity validation controls
- MFA enforcement
- Security event logging
- Attack scenario simulation

**Toggle Switch** - Easily switch between simulated and real services in the UI

### 🐳 Docker-Based Services

All services run in isolated Docker containers:
- Automatic image building
- Health checks and auto-restart
- Network isolation
- Volume mounts for data persistence
- One-command start/stop via Docker Compose

### 📊 Module System

Extensible module architecture:
- **Base Module** - Abstract class for all modules
- **Service Definitions** - Declare Docker services with Dockerfiles
- **Scenario Execution** - Run attack/test scenarios
- **Config Validation** - Pydantic-based configuration
- **Lifecycle Hooks** - Pre/post simulation setup

## 🔧 Usage

### Creating a Simulation

1. Open the dashboard at http://localhost:3000
2. Click "Create New Simulation"
3. Choose a template (saas-startup, community-bank, etc.)
4. Enter a name and click "Create"

### Managing Services

**Via Dashboard:**
1. Click "View Details" on any simulation
2. Navigate to the "Security" tab
3. Toggle "Real Services" switch
4. Click "Start Services" to launch Docker containers
5. Use action buttons to access services (Open WAF, Open Login, Health Check)

**Via CLI:**
\`\`\`bash
# Start services
curl -X POST http://localhost:8080/api/simulations/security-demo/services/start

# Check status
curl http://localhost:8080/api/simulations/security-demo/services/status

# Stop services
curl -X POST http://localhost:8080/api/simulations/security-demo/services/stop
\`\`\`

### Accessing Services

When real services are running:
- **WAF**: http://localhost:8082
- **Web App**: http://localhost:8081
- **Data Bridge API**: http://localhost:8090
  - Health: \`GET /health\`
  - Login: \`POST /api/auth/login\`
  - Users: \`GET /api/users\`
  - Stats: \`GET /api/stats\`

## 📚 Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Detailed architecture and design decisions
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Common commands and API endpoints
- **[MODULES_DESIGN.md](MODULES_DESIGN.md)** - Module system documentation

## 🔍 Troubleshooting

### Services Won't Start

\`\`\`bash
# Check Docker is running
docker ps

# View service logs
docker logs security-demo_data-bridge

# Rebuild images
docker-compose -f simulations/security-demo/docker-compose.yml build
\`\`\`

### Slow Loading

- Check that caching is enabled in \`dashboard/server.py\`
- Ensure WebSocket connections are working
- Verify no duplicate API calls in browser DevTools

## 📝 License

MIT License

---

**Version**: 2.0  
**Last Updated**: November 26, 2025
