# Organization Simulator - Web Dashboard

Modern web-based UI for managing and monitoring your simulated organizations.

## Features

- 📊 **Visual Overview** - See all simulations at a glance with status indicators
- 🎯 **One-Click Control** - Start, stop, clone, and delete simulations with ease
- 📈 **Real-Time Monitoring** - Live CPU, memory, and network statistics
- 🧪 **Integrated Testing** - Run integration and performance tests from the UI
- 🚀 **WebSocket Updates** - Automatic status updates without page refresh
- 🎨 **Modern Design** - Dark theme with smooth animations

## Quick Start

### 1. Install Frontend Dependencies

```bash
cd dashboard
npm install
```

### 2. Start the Dashboard

From the project root:

```bash
# Start backend only (API on port 8080)
./sim dashboard

# Start with frontend instructions
./sim dashboard --dev
```

### 3. Start the Frontend (in another terminal)

```bash
cd dashboard
npm start
```

The dashboard will open at **http://localhost:3000**

## Architecture

### Backend (FastAPI)
- **Port**: 8080
- **API Docs**: http://localhost:8080/docs
- **WebSocket**: ws://localhost:8080/ws

REST Endpoints:
- `GET /api/simulations` - List all simulations
- `GET /api/simulations/{name}` - Get simulation details
- `POST /api/simulations` - Create new simulation
- `POST /api/simulations/{name}/start` - Start simulation
- `POST /api/simulations/{name}/stop` - Stop simulation
- `DELETE /api/simulations/{name}` - Delete simulation
- `POST /api/simulations/clone` - Clone simulation
- `POST /api/simulations/{name}/export` - Export simulation
- `GET /api/simulations/{name}/stats` - Get resource stats
- `POST /api/simulations/{name}/test/integration` - Run integration tests
- `POST /api/simulations/{name}/test/performance` - Run performance tests
- `GET /api/templates` - List available templates

### Frontend (React)
- **Port**: 3000
- **Framework**: React 18
- **Charts**: Recharts
- **HTTP**: Axios

## Components

### SimulationCard
Displays individual simulation with:
- Status indicator (running/stopped)
- Template and organization info
- Resource usage metrics (when running)
- Action buttons (start/stop/clone/export/delete)
- Test buttons (integration/performance)

### CreateSimulationModal
Form for creating new simulations:
- Name input with validation
- Template selector
- Organization size preview

### TestResultsModal
Displays test results:
- Overall pass/fail status
- Individual test results
- Performance metrics
- Response times and throughput

## Real-Time Features

The dashboard uses WebSocket for live updates:

1. **Stats Updates** - Every 5 seconds, resource stats are pushed
2. **Event Notifications** - Simulation lifecycle events broadcast instantly
3. **Automatic Refresh** - UI updates when simulations change state

## Development

### Backend Development

```bash
# With auto-reload
uvicorn dashboard.server:app --reload --port 8080
```

### Frontend Development

```bash
cd dashboard
npm start  # Auto-reloads on file changes
```

### Building for Production

```bash
cd dashboard
npm run build
```

Serve the build folder with any static file server.

## API Examples

### Create a Simulation

```bash
curl -X POST http://localhost:8080/api/simulations \
  -H "Content-Type: application/json" \
  -d '{"name": "my-company", "template": "saas-startup"}'
```

### Run Performance Tests

```bash
curl -X POST http://localhost:8080/api/simulations/my-company/test/performance \
  -H "Content-Type: application/json" \
  -d '{"simulation_name": "my-company", "concurrent_users": 10, "duration": 30}'
```

### Get Real-Time Stats

```bash
curl http://localhost:8080/api/simulations/my-company/stats
```

## Troubleshooting

### Port Already in Use

If port 8080 or 3000 is already in use:

```bash
# Use different backend port
./sim dashboard --port 8081

# Frontend will automatically proxy to the backend
```

### WebSocket Connection Failed

Make sure:
1. Backend server is running on port 8080
2. No firewall blocking WebSocket connections
3. Browser supports WebSockets (all modern browsers do)

### Frontend Can't Connect to API

Check the `proxy` setting in `dashboard/package.json`:

```json
{
  "proxy": "http://localhost:8080"
}
```

## Screenshots

### Dashboard Overview
Grid layout showing all simulations with status and metrics

### Create Simulation
Modal dialog with template selection

### Test Results
Detailed test reports with metrics and pass/fail indicators

## Technology Stack

- **Backend**: FastAPI, Uvicorn, WebSockets
- **Frontend**: React, Recharts, Axios
- **Styling**: Custom CSS with modern design
- **Real-Time**: WebSocket for live updates
