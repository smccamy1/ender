import React from 'react';
import './TechStackView.css';

function TechStackView({ techStack }) {
  if (!techStack || !techStack.components) {
    return (
      <div className="tech-stack-view">
        <div className="no-data">No tech stack data available</div>
      </div>
    );
  }

  const { components, architecture_style, deployment_model, cloud_provider } = techStack;

  // Group components by category
  const groupedComponents = components.reduce((acc, comp) => {
    const category = comp.category || 'other';
    if (!acc[category]) {
      acc[category] = [];
    }
    acc[category].push(comp);
    return acc;
  }, {});

  return (
    <div className="tech-stack-view">
      <div className="tech-overview">
        <h2>Technology Stack Overview</h2>
        <div className="tech-overview-grid">
          <div className="tech-overview-card">
            <div className="overview-icon">🏗️</div>
            <div className="overview-content">
              <div className="overview-label">Architecture Style</div>
              <div className="overview-value">{architecture_style || 'N/A'}</div>
            </div>
          </div>

          <div className="tech-overview-card">
            <div className="overview-icon">🚀</div>
            <div className="overview-content">
              <div className="overview-label">Deployment Model</div>
              <div className="overview-value">{deployment_model || 'N/A'}</div>
            </div>
          </div>

          {cloud_provider && (
            <div className="tech-overview-card">
              <div className="overview-icon">☁️</div>
              <div className="overview-content">
                <div className="overview-label">Cloud Provider</div>
                <div className="overview-value">{cloud_provider}</div>
              </div>
            </div>
          )}

          <div className="tech-overview-card">
            <div className="overview-icon">📦</div>
            <div className="overview-content">
              <div className="overview-label">Total Components</div>
              <div className="overview-value">{components.length}</div>
            </div>
          </div>
        </div>
      </div>

      <div className="tech-components">
        <h2>Components by Category</h2>
        <div className="categories-grid">
          {Object.entries(groupedComponents).map(([category, comps]) => (
            <div key={category} className="category-section">
              <div className="category-header">
                <span className="category-icon">{getCategoryIcon(category)}</span>
                <h3>{formatCategory(category)}</h3>
                <span className="category-count">{comps.length}</span>
              </div>

              <div className="components-list">
                {comps.map((comp, idx) => (
                  <div key={idx} className="component-card">
                    <div className="component-header">
                      <h4>{comp.name}</h4>
                      {comp.version && (
                        <span className="component-version">v{comp.version}</span>
                      )}
                    </div>

                    {comp.description && (
                      <p className="component-description">{comp.description}</p>
                    )}

                    {comp.purpose && (
                      <div className="component-purpose">
                        <strong>Purpose:</strong> {comp.purpose}
                      </div>
                    )}

                    {comp.dependencies && comp.dependencies.length > 0 && (
                      <div className="component-dependencies">
                        <strong>Dependencies:</strong>
                        <div className="dependencies-tags">
                          {comp.dependencies.map((dep, didx) => (
                            <span key={didx} className="dependency-tag">{dep}</span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function formatCategory(category) {
  if (!category) return 'Other';
  return category.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

function getCategoryIcon(category) {
  const cat = category?.toLowerCase() || '';
  if (cat.includes('frontend') || cat.includes('ui')) return '🎨';
  if (cat.includes('backend') || cat.includes('api')) return '⚙️';
  if (cat.includes('database') || cat.includes('storage')) return '💾';
  if (cat.includes('messaging') || cat.includes('queue')) return '📬';
  if (cat.includes('cache')) return '⚡';
  if (cat.includes('monitoring') || cat.includes('observability')) return '📊';
  if (cat.includes('security')) return '🔒';
  if (cat.includes('ci') || cat.includes('cd') || cat.includes('deploy')) return '🚀';
  if (cat.includes('test')) return '🧪';
  if (cat.includes('infrastructure')) return '🏗️';
  if (cat.includes('analytics')) return '📈';
  if (cat.includes('ml') || cat.includes('ai')) return '🤖';
  return '🔧';
}

export default TechStackView;
