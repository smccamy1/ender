import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './SecurityView.css';

function SecurityView({ simulationName }) {
  const [securityData, setSecurityData] = useState(null);
  const [scenarios, setScenarios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedScenario, setSelectedScenario] = useState(null);
  const [scenarioParams, setScenarioParams] = useState({
    intensity: 'medium',
    duration_minutes: 60,
    attack_vectors: []
  });
  const [running, setRunning] = useState(false);
  const [results, setResults] = useState(null);
  const [techStack, setTechStack] = useState([]);
  const [moduleServices, setModuleServices] = useState(null);
  const [showConfig, setShowConfig] = useState(false);
  const [realServicesEnabled, setRealServicesEnabled] = useState(false);
  const [servicesStatus, setServicesStatus] = useState(null);
  const [togglingServices, setTogglingServices] = useState(false);

  useEffect(() => {
    const loadData = async () => {
      // Fetch all data in parallel for faster loading
      // Note: fetchTechStack now also handles checking services status
      await Promise.all([
        fetchSecurityData(),
        fetchScenarios(),
        fetchTechStack(),
        fetchModuleServices()
      ]);
    };
    loadData();
  }, [simulationName]);

  const fetchSecurityData = async () => {
    try {
      const response = await axios.get(`/api/simulations/${simulationName}/security`);
      setSecurityData(response.data.security);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching security data:', error);
      setLoading(false);
    }
  };

  const fetchScenarios = async () => {
    try {
      const response = await axios.get(`/api/simulations/${simulationName}/security/scenarios`);
      setScenarios(response.data.scenarios);
    } catch (error) {
      console.error('Error fetching scenarios:', error);
    }
  };

  const fetchTechStack = async () => {
    try {
      const response = await axios.get(`/api/simulations/${simulationName}`);
      const components = response.data.config?.tech_stack?.components || [];
      const securityTechStack = components.filter(
        tech => ['auth', 'monitoring', 'security'].includes(tech.category) ||
                tech.name.toLowerCase().includes('waf') ||
                tech.name.toLowerCase().includes('security') ||
                tech.name.toLowerCase().includes('mfa')
      );
      setTechStack(securityTechStack);
      
      // While we have the simulation data, also check real_services config
      const enabled = response.data.config?.metadata?.modules?.data?.security?.real_services?.enabled || false;
      setRealServicesEnabled(enabled);
      
      // If enabled, check container status
      if (enabled) {
        const statusResponse = await axios.get(`/api/simulations/${simulationName}/services/status`);
        setServicesStatus(statusResponse.data);
      }
    } catch (error) {
      console.error('Error fetching tech stack:', error);
    }
  };

  const fetchModuleServices = async () => {
    try {
      const response = await axios.get(`/api/simulations/${simulationName}/modules/security/services`);
      setModuleServices(response.data);
    } catch (error) {
      console.error('Error fetching module services:', error);
    }
  };

  const checkServicesStatus = async () => {
    try {
      // Only check status if real services are enabled
      if (realServicesEnabled) {
        const statusResponse = await axios.get(`/api/simulations/${simulationName}/services/status`);
        setServicesStatus(statusResponse.data);
      }
    } catch (error) {
      console.error('Error checking services status:', error);
    }
  };

  const toggleRealServices = async () => {
    setTogglingServices(true);
    try {
      const newValue = !realServicesEnabled;
      
      // Update config
      await axios.post(`/api/simulations/${simulationName}/security/config`, {
        real_services: { enabled: newValue }
      });
      
      setRealServicesEnabled(newValue);
      
      // If enabling, start services
      if (newValue) {
        await startServices();
      } else {
        // If disabling, stop services
        await stopServices();
      }
      
      await checkServicesStatus();
    } catch (error) {
      console.error('Error toggling services:', error);
      alert('Failed to toggle services: ' + error.message);
    } finally {
      setTogglingServices(false);
    }
  };

  const startServices = async () => {
    try {
      const response = await axios.post(`/api/simulations/${simulationName}/services/start`);
      if (response.data.success) {
        alert(`✅ Started ${response.data.services.length} services`);
        await checkServicesStatus();
      }
    } catch (error) {
      console.error('Error starting services:', error);
      alert('Failed to start services. Make sure Docker is running.');
    }
  };

  const stopServices = async () => {
    try {
      const response = await axios.post(`/api/simulations/${simulationName}/services/stop`);
      if (response.data.success) {
        alert('✅ Services stopped');
        await checkServicesStatus();
      }
    } catch (error) {
      console.error('Error stopping services:', error);
    }
  };

  const handleScenarioSelect = (scenario) => {
    setSelectedScenario(scenario);
    setScenarioParams({
      intensity: 'medium',
      duration_minutes: scenario.duration_minutes || 60,
      attack_vectors: scenario.attack_vectors || []
    });
    setResults(null);
  };

  const handleVectorToggle = (vector) => {
    setScenarioParams(prev => ({
      ...prev,
      attack_vectors: prev.attack_vectors.includes(vector)
        ? prev.attack_vectors.filter(v => v !== vector)
        : [...prev.attack_vectors, vector]
    }));
  };

  const runScenario = async () => {
    if (!selectedScenario) return;
    
    setRunning(true);
    setResults(null);
    
    try {
      const response = await axios.post(
        `/api/simulations/${simulationName}/security/scenarios/${selectedScenario.id}/run`,
        {
          scenario_id: selectedScenario.id,
          params: scenarioParams
        }
      );
      
      setResults(response.data.results);
    } catch (error) {
      console.error('Error running scenario:', error);
      alert('Failed to run scenario: ' + (error.response?.data?.detail || error.message));
    } finally {
      setRunning(false);
    }
  };

  if (loading) {
    return <div className="security-view"><div className="loading">Loading security data...</div></div>;
  }

  if (!securityData) {
    return (
      <div className="security-view">
        <div className="security-disabled">
          <h3>🔒 Security Module Not Enabled</h3>
          <p>This simulation does not have the security module enabled.</p>
          <p>Create a new simulation with security module enabled to test attack scenarios.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="security-view">
      <div className="security-header">
        <h2>🔒 Security Testing</h2>
        <div className="header-actions">
          <span className="version-badge">v{securityData.module_version}</span>
          
          {/* Real Services Toggle */}
          <div className="services-toggle">
            <label className="toggle-label">
              <span className="toggle-text">
                {realServicesEnabled ? '🐳 Real Services' : '🎭 Simulated'}
              </span>
              <div className="toggle-switch">
                <input 
                  type="checkbox" 
                  checked={realServicesEnabled}
                  onChange={toggleRealServices}
                  disabled={togglingServices}
                />
                <span className="slider"></span>
              </div>
            </label>
            {servicesStatus && realServicesEnabled && (
              <span className="services-status">
                {servicesStatus.running_containers > 0 ? (
                  <span className="status-running">
                    ✅ {servicesStatus.running_containers} running
                  </span>
                ) : (
                  <span className="status-stopped">⚠️ Not running</span>
                )}
              </span>
            )}
          </div>
          
          <button 
            className="config-toggle-btn"
            onClick={() => setShowConfig(!showConfig)}
          >
            {showConfig ? '🔽 Hide Config' : '⚙️ Show Config'}
          </button>
        </div>
      </div>

      <div className="security-content">
        {/* Mode Indicator Banner */}
        <div className={`mode-banner ${realServicesEnabled ? 'real-mode' : 'sim-mode'}`}>
          {realServicesEnabled ? (
            <>
              <span className="mode-icon">🐳</span>
              <div className="mode-info">
                <strong>Real Services Mode</strong>
                <span>Running actual Docker containers with live services</span>
              </div>
              {servicesStatus && servicesStatus.running_containers > 0 && (
                <div className="mode-actions">
                  <button onClick={stopServices} className="btn-stop">Stop Services</button>
                </div>
              )}
            </>
          ) : (
            <>
              <span className="mode-icon">🎭</span>
              <div className="mode-info">
                <strong>Simulation Mode</strong>
                <span>Code-based simulation without real containers</span>
              </div>
            </>
          )}
        </div>

        {/* Configuration Panel (Collapsible) */}
        {showConfig && (
          <div className="config-panel">
            <div className="config-section">
              <h3>🏗️ Security Tech Stack</h3>
              {techStack.length > 0 ? (
                <div className="tech-stack-grid">
                  {techStack.map((tech, idx) => (
                    <div key={idx} className="tech-card">
                      <div className="tech-header">
                        <span className="tech-icon">
                          {tech.category === 'auth' ? '🔐' : 
                           tech.category === 'monitoring' ? '📊' : '🛡️'}
                        </span>
                        <div className="tech-info">
                          <div className="tech-name">{tech.name}</div>
                          <div className="tech-category">{tech.category}</div>
                        </div>
                      </div>
                      <div className="tech-description">{tech.description}</div>
                      {tech.version && (
                        <div className="tech-version">Version: {tech.version}</div>
                      )}
                      {tech.config && Object.keys(tech.config).length > 0 && (
                        <div className="tech-config">
                          {Object.entries(tech.config).map(([key, value]) => (
                            <div key={key} className="config-item">
                              <span className="config-key">{key}:</span>
                              <span className="config-value">
                                {typeof value === 'boolean' ? (value ? '✓' : '✗') : 
                                 typeof value === 'object' ? JSON.stringify(value, null, 2) :
                                 typeof value === 'number' ? value.toFixed(2) : 
                                 String(value)}
                              </span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="no-data">No security tech stack components found</div>
              )}
            </div>

            {/* Module Services */}
            {moduleServices && moduleServices.services && moduleServices.services.length > 0 && (
              <div className="config-section">
                <h3>🐳 Deployed Services</h3>
                <div className="services-grid">
                  {moduleServices.services.map((service, idx) => (
                    <div key={idx} className="service-card">
                      <div className="service-header">
                        <span className="service-icon">🐳</span>
                        <div className="service-name">{service.name}</div>
                      </div>
                      <div className="service-details">
                        <div className="service-detail">
                          <span className="detail-label">Image:</span>
                          <code className="detail-value">{service.image}</code>
                        </div>
                        {service.ports && (
                          <div className="service-detail">
                            <span className="detail-label">Ports:</span>
                            <code className="detail-value">
                              {Object.entries(service.ports).map(([host, container]) => 
                                `${host}→${container}`
                              ).join(', ')}
                            </code>
                          </div>
                        )}
                        {service.networks && (
                          <div className="service-detail">
                            <span className="detail-label">Network:</span>
                            <span className="detail-value">{service.networks.join(', ')}</span>
                          </div>
                        )}
                      </div>
                      {moduleServices.endpoints && Object.keys(moduleServices.endpoints).length > 0 && (
                        <div className="service-endpoints">
                          {Object.entries(moduleServices.endpoints).map(([name, url]) => (
                            <a 
                              key={name}
                              href={url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="endpoint-link"
                            >
                              🔗 {name}: {url}
                            </a>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Security Status */}
        <div className="security-section">
          <h3>🛡️ Active Security Controls</h3>
          
          {realServicesEnabled && servicesStatus && servicesStatus.running_containers > 0 ? (
            /* Real Services Mode - Show Running Docker Containers */
            <div className="services-grid">
              {servicesStatus.containers.map((container, idx) => {
                const serviceName = container.Names.replace(/^\//, '').replace(`${simulationName}_`, '');
                const ports = container.Ports || 'N/A';
                const status = container.Status;
                const isHealthy = status.includes('healthy') || status.includes('Up');
                
                return (
                  <div key={idx} className="service-card running">
                    <div className="service-header">
                      <span className="service-icon">🐳</span>
                      <div className="service-name-group">
                        <div className="service-name">{serviceName}</div>
                        <div className={`service-status ${isHealthy ? 'healthy' : 'unhealthy'}`}>
                          {isHealthy ? '✅ Running' : '⚠️ Starting'}
                        </div>
                      </div>
                    </div>
                    <div className="service-details">
                      <div className="service-detail">
                        <span className="detail-label">Container:</span>
                        <code className="detail-value">{container.Names.replace(/^\//, '')}</code>
                      </div>
                      <div className="service-detail">
                        <span className="detail-label">Ports:</span>
                        <code className="detail-value">{ports}</code>
                      </div>
                      <div className="service-detail">
                        <span className="detail-label">Status:</span>
                        <span className="detail-value">{status}</span>
                      </div>
                      <div className="service-detail">
                        <span className="detail-label">Image:</span>
                        <code className="detail-value">{container.Image}</code>
                      </div>
                    </div>
                    
                    {/* Quick Actions */}
                    <div className="service-actions">
                      {serviceName.includes('waf') && (
                        <a 
                          href="http://localhost:8082" 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="service-action-btn primary"
                        >
                          🌐 Open WAF
                        </a>
                      )}
                      {serviceName.includes('webapp') && (
                        <a 
                          href="http://localhost:8081" 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="service-action-btn primary"
                        >
                          🌐 Open Login
                        </a>
                      )}
                      {serviceName.includes('bridge') && (
                        <a 
                          href="http://localhost:8090/health" 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="service-action-btn"
                        >
                          📊 Health Check
                        </a>
                      )}
                    </div>
                  </div>
                );
              })}
              
              {/* Service Endpoints Summary */}
              <div className="endpoints-card">
                <div className="endpoints-header">
                  <span className="endpoints-icon">🔗</span>
                  <h4>Service Endpoints</h4>
                </div>
                <div className="endpoints-list">
                  <div className="endpoint-item">
                    <span className="endpoint-label">Main Entry (WAF):</span>
                    <a href="http://localhost:8082" target="_blank" rel="noopener noreferrer" className="endpoint-link">
                      http://localhost:8082
                    </a>
                  </div>
                  <div className="endpoint-item">
                    <span className="endpoint-label">Login Page:</span>
                    <a href="http://localhost:8081" target="_blank" rel="noopener noreferrer" className="endpoint-link">
                      http://localhost:8081
                    </a>
                  </div>
                  <div className="endpoint-item">
                    <span className="endpoint-label">Data Bridge API:</span>
                    <a href="http://localhost:8090" target="_blank" rel="noopener noreferrer" className="endpoint-link">
                      http://localhost:8090
                    </a>
                  </div>
                  <div className="endpoint-item">
                    <span className="endpoint-label">WAF Stats:</span>
                    <a href="http://localhost:8082/waf/stats" target="_blank" rel="noopener noreferrer" className="endpoint-link">
                      http://localhost:8082/waf/stats
                    </a>
                  </div>
                </div>
              </div>
            </div>
          ) : realServicesEnabled ? (
            /* Real Services Enabled but Not Running */
            <div className="no-services-message">
              <span className="message-icon">⚠️</span>
              <div className="message-content">
                <strong>Services Not Running</strong>
                <p>Real services are enabled but no containers are running.</p>
                <button onClick={startServices} className="btn-start-services">
                  🚀 Start Services
                </button>
              </div>
            </div>
          ) : (
            /* Simulated Mode - Show Config-based Controls */
            <div className="controls-grid">
              {securityData.controls.identity_validation && (
                <div className="control-card">
                  <div className="control-header">
                    <span className="control-icon">🔐</span>
                    <span className="control-name">Identity Validation</span>
                    <span className="sim-badge">Simulated</span>
                  </div>
                  <div className="control-details">
                    <div className="control-stat">
                      <span className="stat-label">Provider:</span>
                      <span className="stat-value">{securityData.controls.identity_validation.provider}</span>
                    </div>
                    <div className="control-stat">
                      <span className="stat-label">Detection Rate:</span>
                      <span className="stat-value">{(securityData.controls.identity_validation.detection_rate * 100).toFixed(0)}%</span>
                    </div>
                    <div className="control-stat">
                      <span className="stat-label">Response Time:</span>
                      <span className="stat-value">{securityData.controls.identity_validation.response_time_ms}ms</span>
                    </div>
                  </div>
                </div>
              )}

              {securityData.controls.waf && (
                <div className="control-card">
                  <div className="control-header">
                    <span className="control-icon">🔥</span>
                    <span className="control-name">Web Application Firewall</span>
                    <span className="sim-badge">Simulated</span>
                  </div>
                  <div className="control-details">
                    <div className="control-stat">
                      <span className="stat-label">Provider:</span>
                      <span className="stat-value">{securityData.controls.waf.provider}</span>
                    </div>
                    <div className="control-stat">
                      <span className="stat-label">Rate Limit:</span>
                      <span className="stat-value">{securityData.controls.waf.rules?.rate_limiting || 'N/A'}</span>
                    </div>
                    <div className="control-stat">
                      <span className="stat-label">Bot Detection:</span>
                      <span className="stat-value">{securityData.controls.waf.rules?.bot_detection ? 'Enabled' : 'Disabled'}</span>
                    </div>
                  </div>
                </div>
              )}

              {securityData.controls.mfa && (
                <div className="control-card">
                  <div className="control-header">
                    <span className="control-icon">📱</span>
                    <span className="control-name">Multi-Factor Authentication</span>
                    <span className="sim-badge">Simulated</span>
                  </div>
                  <div className="control-details">
                    <div className="control-stat">
                      <span className="stat-label">Enrollment Rate:</span>
                      <span className="stat-value">{(securityData.controls.mfa.enrollment_rate * 100).toFixed(0)}%</span>
                    </div>
                    <div className="control-stat">
                      <span className="stat-label">Methods:</span>
                      <span className="stat-value">{securityData.controls.mfa.methods.join(', ')}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* User Security Summary */}
        <div className="security-section">
          <h3>👥 User Security Summary</h3>
          <div className="user-stats">
            <div className="stat-box">
              <span className="stat-number">{securityData.users.length}</span>
              <span className="stat-label">Total Users</span>
            </div>
            <div className="stat-box">
              <span className="stat-number">
                {securityData.users.filter(u => u.mfa_enabled).length}
              </span>
              <span className="stat-label">MFA Enabled</span>
            </div>
            <div className="stat-box">
              <span className="stat-number">
                {securityData.users.filter(u => u.risk_score > 0.7).length}
              </span>
              <span className="stat-label">High Risk</span>
            </div>
            <div className="stat-box">
              <span className="stat-number">
                {securityData.users.filter(u => u.security_training.completed).length}
              </span>
              <span className="stat-label">Trained</span>
            </div>
          </div>
        </div>

        {/* Scenario Selection */}
        <div className="security-section">
          <h3>🎯 Available Scenarios</h3>
          <div className="scenarios-grid">
            {scenarios.map(scenario => (
              <div 
                key={scenario.id}
                className={`scenario-card ${selectedScenario?.id === scenario.id ? 'selected' : ''}`}
                onClick={() => handleScenarioSelect(scenario)}
              >
                <h4>{scenario.name}</h4>
                <p>{scenario.description}</p>
                <div className="scenario-meta">
                  <span className="meta-item">⏱️ {scenario.duration_minutes} min</span>
                  <span className="meta-item">🎚️ {scenario.intensity_levels.join(', ')}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Scenario Configuration */}
        {selectedScenario && (
          <div className="security-section scenario-config">
            <h3>⚙️ Configure: {selectedScenario.name}</h3>
            
            <div className="config-group">
              <label>Intensity Level</label>
              <div className="intensity-selector">
                {selectedScenario.intensity_levels.map(level => (
                  <button
                    key={level}
                    className={`intensity-btn ${scenarioParams.intensity === level ? 'active' : ''}`}
                    onClick={() => setScenarioParams(prev => ({ ...prev, intensity: level }))}
                  >
                    {level.toUpperCase()}
                  </button>
                ))}
              </div>
            </div>

            <div className="config-group">
              <label>Duration (minutes)</label>
              <input
                type="range"
                min="5"
                max="120"
                step="5"
                value={scenarioParams.duration_minutes}
                onChange={(e) => setScenarioParams(prev => ({ 
                  ...prev, 
                  duration_minutes: parseInt(e.target.value) 
                }))}
              />
              <span className="duration-value">{scenarioParams.duration_minutes} minutes</span>
            </div>

            <div className="config-group">
              <label>Attack Vectors</label>
              <div className="vectors-grid">
                {selectedScenario.attack_vectors.map(vector => (
                  <label key={vector} className="vector-checkbox">
                    <input
                      type="checkbox"
                      checked={scenarioParams.attack_vectors.includes(vector)}
                      onChange={() => handleVectorToggle(vector)}
                    />
                    <span>{vector.replace(/_/g, ' ')}</span>
                  </label>
                ))}
              </div>
            </div>

            <button 
              className="run-scenario-btn"
              onClick={runScenario}
              disabled={running || scenarioParams.attack_vectors.length === 0}
            >
              {running ? '⏳ Running Scenario...' : '▶️ Run Scenario'}
            </button>
          </div>
        )}

        {/* Results */}
        {results && (
          <div className="security-section results-section">
            <h3>📊 Scenario Results</h3>
            
            <div className="results-summary">
              <div className="result-card success">
                <span className="result-number">{results.attacks_attempted}</span>
                <span className="result-label">Attacks Attempted</span>
              </div>
              <div className="result-card danger">
                <span className="result-number">{results.attacks_successful}</span>
                <span className="result-label">Successful Attacks</span>
              </div>
              <div className="result-card safe">
                <span className="result-number">{results.attacks_blocked}</span>
                <span className="result-label">Attacks Blocked</span>
              </div>
              <div className="result-card info">
                <span className="result-number">{(results.block_rate * 100).toFixed(1)}%</span>
                <span className="result-label">Block Rate</span>
              </div>
            </div>

            {results.controls_triggered && Object.keys(results.controls_triggered).length > 0 && (
              <div className="controls-effectiveness">
                <h4>Control Effectiveness</h4>
                <div className="controls-bars">
                  {Object.entries(results.controls_triggered).map(([control, vectors]) => {
                    // Calculate total blocks for this control
                    const totalBlocks = typeof vectors === 'object' 
                      ? Object.values(vectors).reduce((sum, count) => sum + count, 0)
                      : vectors;
                    
                    return (
                      <div key={control} className="control-bar">
                        <span className="control-label">{control.replace(/_/g, ' ')}</span>
                        <div className="bar-container">
                          <div 
                            className="bar-fill" 
                            style={{ width: `${(totalBlocks / results.attacks_blocked) * 100}%` }}
                          />
                          <span className="bar-value">{totalBlocks} blocks</span>
                        </div>
                        {typeof vectors === 'object' && (
                          <div className="vector-breakdown">
                            {Object.entries(vectors).map(([vector, count]) => (
                              <span key={vector} className="vector-tag">
                                {vector}: {count}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {results.roi_analysis && Object.keys(results.roi_analysis).length > 0 && (
              <div className="roi-section">
                <h4>💰 ROI Analysis</h4>
                <div className="roi-stats">
                  <div className="roi-stat">
                    <span className="roi-label">Attack Cost Prevented</span>
                    <span className="roi-value">${results.roi_analysis.attack_cost_prevented?.toLocaleString() || 0}</span>
                  </div>
                  <div className="roi-stat">
                    <span className="roi-label">Control Cost</span>
                    <span className="roi-value">${results.roi_analysis.control_cost?.toFixed(2) || 0}</span>
                  </div>
                  <div className="roi-stat">
                    <span className="roi-label">ROI</span>
                    <span className="roi-value positive">{results.roi_analysis.roi_percentage?.toFixed(0) || 0}%</span>
                  </div>
                  <div className="roi-stat">
                    <span className="roi-label">Cost Per Block</span>
                    <span className="roi-value">${results.roi_analysis.cost_per_block?.toFixed(2) || 0}</span>
                  </div>
                </div>
              </div>
            )}

            <div className="results-meta">
              <span>Started: {new Date(results.start_time).toLocaleTimeString()}</span>
              <span>Ended: {new Date(results.end_time).toLocaleTimeString()}</span>
              <span>Duration: {results.duration_minutes} minutes</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default SecurityView;
