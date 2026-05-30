import React from 'react';
import './TestResultsModal.css';

function TestResultsModal({ results, onClose }) {
  const { name, type, report, passed } = results;

  const renderIntegrationTests = () => {
    if (!report.tests) return null;

    return (
      <div className="test-results">
        {report.tests.map((test, index) => {
          // Check both 'passed' field and 'status' field for compatibility
          const isPassed = test.passed === true || test.status === 'passed';
          
          return (
            <div key={index} className={`test-item ${isPassed ? 'passed' : 'failed'}`}>
              <div className="test-header">
                <span className="test-icon">{isPassed ? '✅' : '❌'}</span>
                <span className="test-name">{test.name}</span>
              </div>
              {test.message && (
                <div className="test-message">{test.message}</div>
              )}
              {test.details && (
                <div className="test-details">
                  {Object.entries(test.details).map(([key, value]) => (
                    <div key={key} className="detail-item">
                      <span className="detail-key">{key}:</span>
                      <span className="detail-value">{JSON.stringify(value)}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </div>
    );
  };

  const renderPerformanceTests = () => {
    if (!report.tests) return null;

    return (
      <div className="test-results">
        {report.tests.map((test, index) => {
          // Check both 'passed' field and 'status' field for compatibility
          const isPassed = test.passed === true || test.status === 'passed';
          
          return (
            <div key={index} className={`test-item ${isPassed ? 'passed' : 'failed'}`}>
              <div className="test-header">
                <span className="test-icon">{isPassed ? '✅' : '❌'}</span>
                <span className="test-name">{test.name}</span>
              </div>
              {test.metrics && (
                <div className="metrics-grid">
                  {Object.entries(test.metrics).map(([key, value]) => (
                    <div key={key} className="metric-item">
                      <span className="metric-label">{key.replace(/_/g, ' ')}</span>
                      <span className="metric-value">
                        {typeof value === 'number' ? value.toFixed(2) : value}
                      </span>
                    </div>
                  ))}
                </div>
              )}
              {test.message && (
                <div className="test-message">{test.message}</div>
              )}
            </div>
          );
        })}
      </div>
    );
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content large" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>
            {type === 'integration' ? '🧪 Integration' : '⚡ Performance'} Test Results
          </h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <div className="test-summary">
          <div className="summary-item">
            <span className="summary-label">Simulation:</span>
            <span className="summary-value">{name}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Status:</span>
            <span className={`summary-status ${passed ? 'passed' : 'failed'}`}>
              {passed ? '✅ All Tests Passed' : '❌ Some Tests Failed'}
            </span>
          </div>
          {report.duration && (
            <div className="summary-item">
              <span className="summary-label">Duration:</span>
              <span className="summary-value">{report.duration.toFixed(2)}s</span>
            </div>
          )}
        </div>

        <div className="test-content">
          {type === 'integration' ? renderIntegrationTests() : renderPerformanceTests()}
        </div>

        <div className="modal-actions">
          <button className="close-action-btn" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}

export default TestResultsModal;
