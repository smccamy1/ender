import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './SimulationDetail.css';
import CompanyOverview from './CompanyOverview';
import OrgChart from './OrgChart';
import TechStackView from './TechStackView';
import BusinessDomainsView from './BusinessDomainsView';
import SecurityView from './SecurityView';

function SimulationDetail({ simulationName, onBack }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    fetchSimulationDetails();
  }, [simulationName]);

  const fetchSimulationDetails = async () => {
    try {
      console.time('Fetch simulation details');
      const response = await axios.get(`/api/simulations/${simulationName}/details`);
      console.timeEnd('Fetch simulation details');
      console.log('Response received:', response.data.name, 'Status:', response.data.status);
      setData(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching simulation details:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="simulation-detail">
        <div className="loading">Loading simulation details...</div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="simulation-detail">
        <div className="error">Failed to load simulation details</div>
        <button onClick={onBack} className="back-btn">← Back to Dashboard</button>
      </div>
    );
  }

  return (
    <div className="simulation-detail">
      <div className="detail-header">
        <button onClick={onBack} className="back-btn">
          ← Back to Dashboard
        </button>
        <div className="detail-title">
          <h1>{data.name}</h1>
          <span className={`status-badge ${data.status}`}>
            {data.status === 'running' ? '🟢 Running' : '⚫ Stopped'}
          </span>
        </div>
        <div className="detail-meta">
          <span className="meta-badge">{data.template}</span>
          <span className="meta-badge">{data.size}</span>
          <span className="meta-badge">{data.industry}</span>
        </div>
      </div>

      <div className="detail-tabs">
        <button 
          className={`tab-btn ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          📊 Overview
        </button>
        <button 
          className={`tab-btn ${activeTab === 'orgchart' ? 'active' : ''}`}
          onClick={() => setActiveTab('orgchart')}
        >
          🏢 Org Chart
        </button>
        <button 
          className={`tab-btn ${activeTab === 'techstack' ? 'active' : ''}`}
          onClick={() => setActiveTab('techstack')}
        >
          ⚙️ Tech Stack
        </button>
        <button 
          className={`tab-btn ${activeTab === 'domains' ? 'active' : ''}`}
          onClick={() => setActiveTab('domains')}
        >
          💼 Business Domains
        </button>
        <button 
          className={`tab-btn ${activeTab === 'security' ? 'active' : ''}`}
          onClick={() => setActiveTab('security')}
        >
          🔒 Security
        </button>
      </div>

      <div className="detail-content">
        {activeTab === 'overview' && <CompanyOverview data={data} />}
        {activeTab === 'orgchart' && <OrgChart organization={data.organization} />}
        {activeTab === 'techstack' && <TechStackView techStack={data.tech_stack} />}
        {activeTab === 'domains' && <BusinessDomainsView domains={data.business_domains} />}
        {activeTab === 'security' && <SecurityView simulationName={simulationName} />}
      </div>
    </div>
  );
}

export default SimulationDetail;
