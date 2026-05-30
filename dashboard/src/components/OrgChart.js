import React from 'react';
import './OrgChart.css';

function OrgChart({ organization }) {
  if (!organization || !organization.departments) {
    return (
      <div className="org-chart">
        <div className="no-data">No organizational data available</div>
      </div>
    );
  }

  const { departments, executives } = organization;

  return (
    <div className="org-chart">
      <div className="org-chart-header">
        <h2>Organization Structure</h2>
        <div className="org-stats">
          <div className="org-stat">
            <span className="stat-number">{departments.length}</span>
            <span className="stat-label">Departments</span>
          </div>
          <div className="org-stat">
            <span className="stat-number">{executives?.length || 0}</span>
            <span className="stat-label">Executives</span>
          </div>
          <div className="org-stat">
            <span className="stat-number">{organization.employee_count || 0}</span>
            <span className="stat-label">Total Employees</span>
          </div>
        </div>
      </div>

      {executives && executives.length > 0 && (
        <div className="executives-section">
          <h3>Executive Leadership</h3>
          <div className="executives-chart">
            {executives.map((exec, idx) => (
              <div key={idx} className="exec-node">
                <div className="exec-avatar-large">
                  {exec.name.split(' ').map(n => n[0]).join('')}
                </div>
                <div className="exec-details">
                  <div className="exec-name">{exec.name}</div>
                  <div className="exec-role">{exec.title}</div>
                  {exec.department && exec.department !== 'Executive' && (
                    <div className="exec-dept-badge">{exec.department}</div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="departments-section">
        <h3>Department Structure</h3>
        <div className="departments-chart">
          {departments.map((dept, idx) => (
            <div key={idx} className="dept-node">
              <div className="dept-header">
                <div className="dept-icon">
                  {getDeptIcon(dept.name)}
                </div>
                <div className="dept-title-section">
                  <h4>{dept.name}</h4>
                  <div className="dept-head">{dept.head_title}</div>
                </div>
              </div>
              
              <div className="dept-body">
                <div className="dept-info-row">
                  <span className="dept-label">Employees:</span>
                  <span className="dept-value">{dept.employee_count}</span>
                </div>
                
                {dept.description && (
                  <p className="dept-desc">{dept.description}</p>
                )}

                {dept.functions && dept.functions.length > 0 && (
                  <div className="dept-functions-list">
                    <strong>Key Functions:</strong>
                    <ul>
                      {dept.functions.slice(0, 5).map((func, fidx) => (
                        <li key={fidx}>{func}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {dept.sub_departments && dept.sub_departments.length > 0 && (
                  <div className="sub-departments">
                    <strong>Sub-departments:</strong>
                    <div className="sub-dept-list">
                      {dept.sub_departments.map((subDept, sidx) => (
                        <div key={sidx} className="sub-dept-item">
                          <div className="sub-dept-name">{subDept.name}</div>
                          <div className="sub-dept-count">{subDept.employee_count} emp</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function getDeptIcon(deptName) {
  const name = deptName.toLowerCase();
  if (name.includes('engineering') || name.includes('technology')) return '⚙️';
  if (name.includes('sales')) return '💰';
  if (name.includes('marketing')) return '📢';
  if (name.includes('operations') || name.includes('ops')) return '🔧';
  if (name.includes('hr') || name.includes('human')) return '👥';
  if (name.includes('finance')) return '💵';
  if (name.includes('legal')) return '⚖️';
  if (name.includes('product')) return '📦';
  if (name.includes('customer') || name.includes('support')) return '🎧';
  if (name.includes('design')) return '🎨';
  if (name.includes('data') || name.includes('analytics')) return '📊';
  if (name.includes('security')) return '🔒';
  return '🏢';
}

export default OrgChart;
