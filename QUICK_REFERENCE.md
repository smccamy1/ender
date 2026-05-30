# Quick Reference Guide

## Starting the Application

```bash
# Terminal 1: Start Backend
python -m uvicorn dashboard.server:app --host 0.0.0.0 --port 8080 --reload

# Terminal 2: Start Frontend
cd dashboard
npm start
```

Access at: **http://localhost:3000**

## Common API Endpoints

### Simulations

```bash
# List all simulations
curl http://localhost:8080/api/simulations

# Get simulation details
curl http://localhost:8080/api/simulations/security-demo

# Create simulation
curl -X POST http://localhost:8080/api/simulations \
  -H "Content-Type: application/json" \
  -d '{"name":"my-sim","template":"saas-startup"}'

# Delete simulation
curl -X DELETE http://localhost:8080/api/simulations/my-sim
```

### Docker Services

```bash
# Start services
curl -X POST http://localhost:8080/api/simulations/security-demo/services/start

# Stop services
curl -X POST http://localhost:8080/api/simulations/security-demo/services/stop

# Check status
curl http://localhost:8080/api/simulations/security-demo/services/status
```

### Security Module

```bash
# Get security data
curl http://localhost:8080/api/simulations/security-demo/security

# List scenarios
curl http://localhost:8080/api/simulations/security-demo/security/scenarios

# Update security config
curl -X POST http://localhost:8080/api/simulations/security-demo/security/config \
  -H "Content-Type: application/json" \
  -d '{"real_services":{"enabled":true}}'
```

## Docker Service URLs

When real services are running:

- **WAF**: http://localhost:8082
- **Web App**: http://localhost:8081  
- **Data Bridge**: http://localhost:8090

### Data Bridge API

```bash
# Health check
curl http://localhost:8090/health

# Login
curl -X POST http://localhost:8090/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Get users (requires JWT)
curl http://localhost:8090/api/users \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Get simulation info
curl http://localhost:8090/api/simulation

# Get stats
curl http://localhost:8090/api/stats
```

## Docker Commands

```bash
# View running containers
docker ps

# View logs
docker logs security-demo_data-bridge
docker logs -f security-demo_waf  # Follow logs

# Stop all containers for a simulation
docker-compose -f simulations/security-demo/docker-compose.yml down

# Rebuild images
docker-compose -f simulations/security-demo/docker-compose.yml build

# View networks
docker network ls | grep security-demo

# Check ports
lsof -i:8080  # Backend
lsof -i:3000  # Frontend
lsof -i:8090  # Data Bridge
lsof -i:8081  # Web App
lsof -i:8082  # WAF
```

## File Locations

```bash
# Simulation configurations
simulations/{name}/simulation.json

# Docker Compose files
simulations/{name}/docker-compose.yml

# Simulation state
.simulator/state/{name}.json

# Service Dockerfiles
simulator/services/data_bridge/Dockerfile
simulator/services/security/webapp/Dockerfile
simulator/services/security/waf/Dockerfile

# Module definitions
simulator/modules/security/module.py
simulator/modules/base_module.py
```

## Common Tasks

### Toggle Real Services

**Via UI**: Security tab → Toggle "Real Services" switch

**Via API**:
```bash
# Enable
curl -X POST http://localhost:8080/api/simulations/security-demo/security/config \
  -H "Content-Type: application/json" \
  -d '{"real_services":{"enabled":true}}'

# Then start services
curl -X POST http://localhost:8080/api/simulations/security-demo/services/start
```

### View Service Health

```bash
# Data Bridge
curl http://localhost:8090/health

# Web App
curl http://localhost:8081/health

# WAF
curl http://localhost:8082/health
```

### Debugging

```bash
# Check backend logs
tail -f server.log

# Check if services are running
docker ps | grep security-demo

# View service logs
docker logs security-demo_data-bridge 2>&1 | tail -20

# Check Docker network
docker network inspect security-demo-network

# Verify images exist
docker images | grep simulator
```

### Clean Up

```bash
# Stop all simulation services
for sim in simulations/*/; do
  if [ -f "$sim/docker-compose.yml" ]; then
    docker-compose -f "$sim/docker-compose.yml" down
  fi
done

# Remove dangling images
docker image prune -f

# Remove unused networks
docker network prune -f
```

## Environment Variables

Create `.env` file:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8080

# Docker
DOCKER_NETWORK=sim-network

# Security
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256

# Logging
LOG_LEVEL=INFO
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port
lsof -i:8080
lsof -i:3000

# Kill process
kill -9 <PID>
```

### Docker Won't Start

```bash
# Check Docker is running
docker ps

# Restart Docker Desktop
# macOS: Docker Desktop → Restart
# Linux: sudo systemctl restart docker
```

### Services Not Accessible

```bash
# Check containers are running
docker ps | grep security-demo

# Check container logs for errors
docker logs security-demo_waf

# Verify port mappings
docker port security-demo_waf
```

### Frontend Won't Connect

```bash
# Check backend is running
curl http://localhost:8080/api/simulations

# Check CORS configuration in dashboard/server.py
# Should allow http://localhost:3000

# Clear browser cache
# Chrome: Cmd+Shift+R (Mac) / Ctrl+Shift+R (Windows)
```

## Development Tips

### Hot Reload

- **Backend**: Use `--reload` flag with uvicorn
- **Frontend**: npm start enables hot reload automatically

### VS Code Launch Config

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "FastAPI Backend",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "dashboard.server:app",
        "--host", "0.0.0.0",
        "--port", "8080",
        "--reload"
      ],
      "jinja": true
    }
  ]
}
```

### Testing

```bash
# Backend tests
pytest simulator/

# Frontend tests  
cd dashboard && npm test

# Integration tests
pytest simulator/tests/integration/
```

## Performance Tips

1. **Enable Caching**: Simulation list and stats are cached
2. **Use WebSocket**: For real-time updates instead of polling
3. **Parallel Calls**: Frontend uses Promise.all() for speed
4. **File-Based State**: Fast status checks without Docker API
5. **Limit Logs**: Docker logs can slow things down if too verbose

---

**Last Updated**: November 26, 2025
