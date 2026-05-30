import React from 'react';
import './SimulationCard.css';

function SimulationCard({ simulation, onStart, onStop, onDelete, onClone, onExport, onTest, onViewDetails }) {
  const isRunning = simulation.status === 'running';

  const formatBytes = (bytes) => {
    if (!bytes) return 'N/A';
    const mb = bytes / (1024 * 1024);
    return `${mb.toFixed(1)} MB`;
  };

  const formatPercent = (value) => {
    if (value === undefined || value === null) return 'N/A';
    return `${value.toFixed(2)}%`;
  };

  return (
    <div className={`simulation-card ${isRunning ? 'running' : 'stopped'}`}>
      <div className="card-header">
        <div className="card-title">
          <h3>{simulation.name}</h3>
          <span className={`status-badge ${simulation.status}`}>
            {isRunning ? '🟢 Running' : '⚫ Stopped'}
          </span>
        </div>
        <div className="card-meta">
          <span className="template-badge">{simulation.template}</span>
          <span className="size-badge">{simulation.size}</span>
        </div>
      </div>

      <div className="card-info">
        <div className="info-row">
          <span className="info-label">Industry:</span>
          <span className="info-value">{simulation.industry}</span>
        </div>
        <div className="info-row">
          <span className="info-label">Employees:</span>
          <span className="info-value">{simulation.employee_count || 'N/A'}</span>
        </div>
        <div className="info-row">
          <span className="info-label">Created:</span>
          <span className="info-value">
            {new Date(simulation.created).toLocaleDateString()}
          </span>
        </div>
      </div>

      {isRunning && simulation.stats && (
        <div className="card-stats">
          <h4>Resource Usage</h4>
          <div className="stats-grid">
            <div className="stat-item">
              <span className="stat-label">CPU</span>
              <span className="stat-value">{formatPercent(simulation.stats.total_cpu)}</span>
            </div>
            <div className="stat-item">
              <span className="stat-label">Memory</span>
              <span className="stat-value">{formatBytes(simulation.stats.total_memory)}</span>
            </div>
            <div className="stat-item">
              <span className="stat-label">Network RX</span>
              <span className="stat-value">{formatBytes(simulation.stats.total_network_rx)}</span>
            </div>
            <div className="stat-item">
              <span className="stat-label">Network TX</span>
              <span className="stat-value">{formatBytes(simulation.stats.total_network_tx)}</span>
            </div>
          </div>
          <div className="containers-count">
            {simulation.stats.containers?.length || 0} containers running
          </div>
        </div>
      )}

      <div className="card-actions">
        <div className="action-row">
          <button 
            className="action-btn details-btn"
            onClick={() => onViewDetails(simulation.name)}
          >
            📊 View Details
          </button>
        </div>
        <div className="action-row">
          {!isRunning ? (
            <button 
              className="action-btn start-btn"
              onClick={() => onStart(simulation.name)}
            >
              ▶️ Start
            </button>
          ) : (
            <button 
              className="action-btn stop-btn"
              onClick={() => onStop(simulation.name)}
            >
              ⏸️ Stop
            </button>
          )}
          <button 
            className="action-btn clone-btn"
            onClick={() => onClone(simulation.name)}
          >
            📋 Clone
          </button>
          <button 
            className="action-btn export-btn"
            onClick={() => onExport(simulation.name)}
          >
            📦 Export
          </button>
        </div>
        
        {isRunning && (
          <div className="action-row">
            <button 
              className="action-btn test-btn"
              onClick={() => onTest(simulation.name, 'integration')}
            >
              🧪 Integration Test
            </button>
            <button 
              className="action-btn test-btn"
              onClick={() => onTest(simulation.name, 'performance')}
            >
              ⚡ Performance Test
            </button>
          </div>
        )}
        
        <div className="action-row">
          <button 
            className="action-btn delete-btn"
            onClick={() => onDelete(simulation.name)}
          >
            🗑️ Delete
          </button>
        </div>
      </div>
    </div>
  );
}

export default SimulationCard;
