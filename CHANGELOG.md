# Changelog

## [Phase 3 - Web Dashboard] - November 26, 2025

### Added
- **Web Dashboard** - Complete full-stack application for visual simulation management
  - FastAPI backend with 13 REST endpoints + WebSocket support
  - React 18 frontend with modern, responsive UI
  - Real-time monitoring with 5-second update intervals
  - Integrated testing UI for integration and performance tests
  
- **Dashboard Backend** (`dashboard/server.py`)
  - REST API endpoints for full simulation lifecycle (CRUD operations)
  - WebSocket endpoint for real-time stats broadcasting
  - Integration with SimulationOrchestrator, SimulationMonitor, and test agents
  - 2-second response caching for improved performance
  - Cache invalidation on mutations
  - Optional stats parameter for fast initial page loads
  
- **Dashboard Frontend** (`dashboard/src/`)
  - Main App component with state management
  - SimulationCard component with action buttons
  - CreateSimulationModal for new simulations
  - TestResultsModal for displaying test results
  - WebSocket connection with 1-second delay for performance
  - Real-time stats merging and display
  
- **Performance Optimizations**
  - Initial API calls skip stats for instant page load
  - WebSocket connection delayed 1 second after page render
  - Stats fetched only for running simulations
  - 2-second cache on simulation list endpoint
  - Reduced Docker API calls (quick container check vs full stats)

### Enhanced
- **IntegrationAgent** - Comprehensive testing with 9 tests
  - API health checks for all services
  - CRUD operation validation
  - Data consistency verification
  - Returns structured results with pass/fail status
  
- **PerformanceAgent** - Load and stress testing with 5 scenarios
  - Baseline response time testing
  - Load testing (10 concurrent, 100 requests)
  - Stress testing (50 concurrent, 200 requests)
  - Sustained load testing (5 req/sec for 10 seconds)
  - Spike testing with recovery metrics
  - Detailed metrics: avg/median/p95 times, throughput, success rates

### Fixed
- Integration test endpoint initialization (use `run_tests()` method)
- Performance test endpoint initialization (use `run_tests()` method)
- Data mapping for employee count (read from `organization.employee_count`)
- Data mapping for creation date (use `created_at` field)
- Resource stats normalization (memory_mb → total_memory in bytes)
- Test result display (check both `passed` and `status` fields)
- Slow page loads (optimized stats fetching strategy)

### Documentation
- Updated ARCHITECTURE.md with dashboard components and data flows
- Updated FEATURES.md with web dashboard features
- Updated README.md with dashboard quick start
- Added detailed dashboard documentation in dashboard/README.md

### Technical Details
- **Backend**: FastAPI 0.104.0, Uvicorn 0.24.0, Python 3.9+
- **Frontend**: React 18.2.0, Axios 1.6.0, react-scripts 5.0.1
- **Communication**: REST API + WebSocket for real-time updates
- **Docker Integration**: docker-py for container management and stats
- **Performance**: <100ms initial page load, 5s stat refresh intervals

### Commands
- `./sim dashboard` - Start dashboard (backend on 8080, frontend on 3001)
- Dashboard accessible at http://localhost:3001

---

## [Phase 2 - Testing Enhancement] - November 2025

### Added
- Integration testing framework
- Performance testing framework
- Customer experience testing agent
- Authentication testing agent
- Test result reporting (HTML + JSON)

---

## [Phase 1 - Core Enhancement] - November 2025

### Added
- 6 organization templates
- AI-powered generation agents
- Docker-based simulation runtime
- CLI interface
- Clone and export functionality
- Real-time monitoring
