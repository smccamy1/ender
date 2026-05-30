import React from 'react';
import './CompanyOverview.css';

function CompanyOverview({ data }) {
  const org = data.organization || {};
  
  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    try {
      return new Date(dateStr).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      });
    } catch {
      return dateStr;
    }
  };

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
    <div className="company-overview">
      <section className="overview-section">
        <h2>Company Information</h2>
        <div className="info-grid">
          <div className="info-card">
            <div className="info-icon">🏢</div>
            <div className="info-content">
              <div className="info-label">Company Name</div>
              <div className="info-value">{org.name || data.name}</div>
            </div>
          </div>

          <div className="info-card">
            <div className="info-icon">📊</div>
            <div className="info-content">
              <div className="info-label">Organization Size</div>
              <div className="info-value">{data.size}</div>
            </div>
          </div>

          <div className="info-card">
            <div className="info-icon">🏭</div>
            <div className="info-content">
              <div className="info-label">Industry</div>
              <div className="info-value">{data.industry}</div>
            </div>
          </div>

          <div className="info-card">
            <div className="info-icon">👥</div>
            <div className="info-content">
              <div className="info-label">Total Employees</div>
              <div className="info-value">{org.employee_count || 'N/A'}</div>
            </div>
          </div>

          <div className="info-card">
            <div className="info-icon">📅</div>
            <div className="info-content">
              <div className="info-label">Created</div>
              <div className="info-value">{formatDate(data.created_at)}</div>
            </div>
          </div>

          <div className="info-card">
            <div className="info-icon">📋</div>
            <div className="info-content">
              <div className="info-label">Template</div>
              <div className="info-value">{data.template}</div>
            </div>
          </div>
        </div>
      </section>

      {org.description && (
        <section className="overview-section">
          <h2>Company Description</h2>
          <div className="description-box">
            <p>{org.description}</p>
          </div>
        </section>
      )}

      <section className="overview-section">
        <h2>Organizational Structure</h2>
        <div className="dept-grid">
          {org.departments && org.departments.map((dept, idx) => (
            <div key={idx} className="dept-card">
              <h3>{dept.name}</h3>
              <p className="dept-description">{dept.description}</p>
              <div className="dept-stats">
                <div className="dept-stat">
                  <span className="stat-label">Head:</span>
                  <span className="stat-value">{dept.head_title}</span>
                </div>
                <div className="dept-stat">
                  <span className="stat-label">Employees:</span>
                  <span className="stat-value">{dept.employee_count}</span>
                </div>
              </div>
              {dept.functions && dept.functions.length > 0 && (
                <div className="dept-functions">
                  <strong>Functions:</strong>
                  <ul>
                    {dept.functions.map((func, fidx) => (
                      <li key={fidx}>{func}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      {org.executives && org.executives.length > 0 && (
        <section className="overview-section">
          <h2>Executive Team</h2>
          <div className="exec-grid">
            {org.executives.map((exec, idx) => (
              <div key={idx} className="exec-card">
                <div className="exec-avatar">
                  {exec.name.split(' ').map(n => n[0]).join('')}
                </div>
                <div className="exec-info">
                  <h3>{exec.name}</h3>
                  <p className="exec-title">{exec.title}</p>
                  <p className="exec-email">{exec.email}</p>
                  {exec.department && (
                    <span className="exec-dept">{exec.department}</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {data.status === 'running' && (
        <section className="overview-section">
          <h2>Current Resource Usage</h2>
          {data.stats && data.stats.status === 'running' && data.stats.totals ? (
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon">🖥️</div>
                <div className="stat-content">
                  <div className="stat-label">CPU Usage</div>
                  <div className="stat-value">{formatPercent(data.stats.totals.cpu_percent)}</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon">💾</div>
                <div className="stat-content">
                  <div className="stat-label">Memory Usage</div>
                  <div className="stat-value">{data.stats.totals.memory_mb.toFixed(1)} MB</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon">📥</div>
                <div className="stat-content">
                  <div className="stat-label">Network RX</div>
                  <div className="stat-value">{data.stats.totals.network_rx_mb.toFixed(2)} MB</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon">📤</div>
                <div className="stat-content">
                  <div className="stat-label">Network TX</div>
                  <div className="stat-value">{data.stats.totals.network_tx_mb.toFixed(2)} MB</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon">🐳</div>
                <div className="stat-content">
                  <div className="stat-label">Containers</div>
                  <div className="stat-value">{data.stats.container_count || 0}</div>
                </div>
              </div>
            </div>
          ) : (
            <div className="stats-loading">
              <p>📊 Stats will appear within 10 seconds...</p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

export default CompanyOverview;
