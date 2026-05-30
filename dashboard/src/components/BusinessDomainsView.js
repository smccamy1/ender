import React from 'react';
import './BusinessDomainsView.css';

function BusinessDomainsView({ domains }) {
  if (!domains || domains.length === 0) {
    return (
      <div className="business-domains-view">
        <div className="no-data">No business domains data available</div>
      </div>
    );
  }

  return (
    <div className="business-domains-view">
      <div className="domains-header">
        <h2>Business Domains</h2>
        <div className="domains-count">
          <span className="count-number">{domains.length}</span>
          <span className="count-label">Active Domains</span>
        </div>
      </div>

      <div className="domains-grid">
        {domains.map((domain, idx) => (
          <div key={idx} className="domain-card">
            <div className="domain-header">
              <div className="domain-icon">{getDomainIcon(domain.name)}</div>
              <div className="domain-title-section">
                <h3>{domain.name}</h3>
                {domain.category && (
                  <span className="domain-category">{domain.category}</span>
                )}
              </div>
            </div>

            {domain.description && (
              <p className="domain-description">{domain.description}</p>
            )}

            {domain.key_capabilities && domain.key_capabilities.length > 0 && (
              <div className="domain-section">
                <h4>Key Capabilities</h4>
                <ul className="capabilities-list">
                  {domain.key_capabilities.map((cap, cidx) => (
                    <li key={cidx}>{cap}</li>
                  ))}
                </ul>
              </div>
            )}

            {domain.data_entities && domain.data_entities.length > 0 && (
              <div className="domain-section">
                <h4>Data Entities</h4>
                <div className="entities-tags">
                  {domain.data_entities.map((entity, eidx) => (
                    <span key={eidx} className="entity-tag">{entity}</span>
                  ))}
                </div>
              </div>
            )}

            {domain.api_endpoints && domain.api_endpoints.length > 0 && (
              <div className="domain-section">
                <h4>API Endpoints</h4>
                <div className="endpoints-list">
                  {domain.api_endpoints.slice(0, 5).map((endpoint, eidx) => (
                    <div key={eidx} className="endpoint-item">
                      <span className="endpoint-method">{endpoint.method || 'GET'}</span>
                      <span className="endpoint-path">{endpoint.path || endpoint}</span>
                    </div>
                  ))}
                  {domain.api_endpoints.length > 5 && (
                    <div className="endpoints-more">
                      +{domain.api_endpoints.length - 5} more endpoints
                    </div>
                  )}
                </div>
              </div>
            )}

            {domain.dependencies && domain.dependencies.length > 0 && (
              <div className="domain-section">
                <h4>Dependencies</h4>
                <div className="dependencies-tags">
                  {domain.dependencies.map((dep, didx) => (
                    <span key={didx} className="dependency-tag">{dep}</span>
                  ))}
                </div>
              </div>
            )}

            {domain.bounded_context && (
              <div className="domain-section">
                <h4>Bounded Context</h4>
                <p className="bounded-context-text">{domain.bounded_context}</p>
              </div>
            )}

            {domain.microservices && domain.microservices.length > 0 && (
              <div className="domain-section">
                <h4>Microservices</h4>
                <div className="microservices-list">
                  {domain.microservices.map((service, sidx) => (
                    <div key={sidx} className="microservice-item">
                      <span className="service-icon">🐳</span>
                      <span className="service-name">{service.name || service}</span>
                      {service.port && (
                        <span className="service-port">:{service.port}</span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function getDomainIcon(domainName) {
  const name = domainName?.toLowerCase() || '';
  if (name.includes('user') || name.includes('auth') || name.includes('account')) return '👤';
  if (name.includes('payment') || name.includes('billing') || name.includes('finance')) return '💳';
  if (name.includes('order') || name.includes('cart') || name.includes('checkout')) return '🛒';
  if (name.includes('product') || name.includes('catalog') || name.includes('inventory')) return '📦';
  if (name.includes('shipping') || name.includes('delivery') || name.includes('fulfillment')) return '🚚';
  if (name.includes('customer') || name.includes('crm')) return '👥';
  if (name.includes('analytics') || name.includes('report')) return '📊';
  if (name.includes('notification') || name.includes('messaging')) return '📬';
  if (name.includes('search')) return '🔍';
  if (name.includes('review') || name.includes('rating')) return '⭐';
  if (name.includes('support') || name.includes('help')) return '🎧';
  if (name.includes('marketing') || name.includes('campaign')) return '📢';
  return '💼';
}

export default BusinessDomainsView;
