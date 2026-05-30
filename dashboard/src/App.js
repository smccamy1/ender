import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';
import SimulationCard from './components/SimulationCard';
import CreateSimulationModal from './components/CreateSimulationModal';
import TestResultsModal from './components/TestResultsModal';
import SimulationDetail from './components/SimulationDetail';
import TemplateCreator from './components/TemplateCreator';
import { API_BASE_URL } from './config';

// Configure axios to use direct backend URL instead of proxy
axios.defaults.baseURL = API_BASE_URL;

function App() {
  const [simulations, setSimulations] = useState([]);
  const [templates, setTemplates] = useState([]);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showTemplateCreator, setShowTemplateCreator] = useState(false);
  const [testResults, setTestResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedSimulation, setSelectedSimulation] = useState(null);

  // Fetch simulations
  const fetchSimulations = async () => {
    try {
      const response = await axios.get('/api/simulations');
      setSimulations(response.data.simulations || []);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching simulations:', error);
      setLoading(false);
    }
  };

  // Fetch templates
  const fetchTemplates = async () => {
    try {
      const response = await axios.get('/api/templates');
      setTemplates(response.data.templates || []);
    } catch (error) {
      console.error('Error fetching templates:', error);
    }
  };

  // WebSocket connection
  useEffect(() => {
    fetchSimulations();
    fetchTemplates();

    // Delay WebSocket connection to let page load first
    let socket;
    const wsTimeout = setTimeout(() => {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const wsUrl = `${protocol}//${window.location.hostname}:8080/ws`;
      socket = new WebSocket(wsUrl);

      socket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        if (data.type === 'stats_update') {
          setSimulations(prev => {
            return prev.map(sim => {
              const updated = data.simulations.find(s => s.name === sim.name);
              if (updated) {
                return { ...sim, stats: updated.stats };
              }
              return sim;
            });
          });
        } else if (data.type === 'simulation_created' || 
                   data.type === 'simulation_started' ||
                   data.type === 'simulation_stopped' ||
                   data.type === 'simulation_deleted' ||
                   data.type === 'simulation_cloned') {
          fetchSimulations();
        }
      };

      socket.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
    }, 1000); // Wait 1 second before connecting WebSocket

    return () => {
      clearTimeout(wsTimeout);
      if (socket) {
        socket.close();
      }
    };
  }, []);

  const handleCreateSimulation = async (name, template) => {
    try {
      await axios.post('/api/simulations', { name, template });
      setShowCreateModal(false);
      fetchSimulations();
    } catch (error) {
      alert('Error creating simulation: ' + error.message);
    }
  };

  const handleStartSimulation = async (name) => {
    try {
      await axios.post(`/api/simulations/${name}/start`);
      fetchSimulations();
    } catch (error) {
      alert('Error starting simulation: ' + error.message);
    }
  };

  const handleStopSimulation = async (name) => {
    try {
      await axios.post(`/api/simulations/${name}/stop`);
      fetchSimulations();
    } catch (error) {
      alert('Error stopping simulation: ' + error.message);
    }
  };

  const handleDeleteSimulation = async (name) => {
    if (window.confirm(`Are you sure you want to delete "${name}"?`)) {
      try {
        await axios.delete(`/api/simulations/${name}`);
        fetchSimulations();
      } catch (error) {
        alert('Error deleting simulation: ' + error.message);
      }
    }
  };

  const handleCloneSimulation = async (name) => {
    const newName = prompt(`Enter name for cloned simulation:`, `${name}-clone`);
    if (newName) {
      const scale = prompt('Enter scale factor (e.g., 1.0, 2.0):', '1.0');
      try {
        await axios.post('/api/simulations/clone', {
          source_name: name,
          new_name: newName,
          scale: parseFloat(scale)
        });
        fetchSimulations();
      } catch (error) {
        alert('Error cloning simulation: ' + error.message);
      }
    }
  };

  const handleExportSimulation = async (name) => {
    try {
      const response = await axios.post(`/api/simulations/${name}/export`);
      alert(`Exported to: ${response.data.path}`);
    } catch (error) {
      alert('Error exporting simulation: ' + error.message);
    }
  };

  const handleRunTests = async (name, testType) => {
    try {
      const endpoint = testType === 'integration' 
        ? `/api/simulations/${name}/test/integration`
        : `/api/simulations/${name}/test/performance`;
      
      const body = testType === 'performance' 
        ? { simulation_name: name, concurrent_users: 10, duration: 30 }
        : {};

      const response = await axios.post(endpoint, body);
      setTestResults({
        name,
        type: testType,
        ...response.data
      });
    } catch (error) {
      alert('Error running tests: ' + error.message);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <div className="header-content">
          <h1>🏢 Organization Simulator</h1>
          <div className="header-actions">
            <button 
              className="create-btn template-btn"
              onClick={() => setShowTemplateCreator(true)}
            >
              📋 Create Template
            </button>
            <button 
              className="create-btn"
              onClick={() => setShowCreateModal(true)}
            >
              + Create Simulation
            </button>
          </div>
        </div>
      </header>

      <main className="App-main">
        {selectedSimulation ? (
          <SimulationDetail 
            simulationName={selectedSimulation}
            onBack={() => setSelectedSimulation(null)}
          />
        ) : loading ? (
          <div className="loading">Loading simulations...</div>
        ) : simulations.length === 0 ? (
          <div className="empty-state">
            <h2>No simulations yet</h2>
            <p>Create your first simulation to get started</p>
            <button 
              className="create-btn-large"
              onClick={() => setShowCreateModal(true)}
            >
              + Create Simulation
            </button>
          </div>
        ) : (
          <div className="simulations-grid">
            {simulations.map(sim => (
              <SimulationCard
                key={sim.name}
                simulation={sim}
                onStart={handleStartSimulation}
                onStop={handleStopSimulation}
                onDelete={handleDeleteSimulation}
                onClone={handleCloneSimulation}
                onExport={handleExportSimulation}
                onTest={handleRunTests}
                onViewDetails={() => setSelectedSimulation(sim.name)}
              />
            ))}
          </div>
        )}
      </main>

      {showCreateModal && (
        <CreateSimulationModal
          templates={templates}
          onClose={() => setShowCreateModal(false)}
          onCreate={handleCreateSimulation}
        />
      )}

      {showTemplateCreator && (
        <TemplateCreator
          onClose={() => setShowTemplateCreator(false)}
          onCreate={() => {
            fetchTemplates();
            setShowTemplateCreator(false);
          }}
        />
      )}

      {testResults && (
        <TestResultsModal
          results={testResults}
          onClose={() => setTestResults(null)}
        />
      )}
    </div>
  );
}

export default App;
