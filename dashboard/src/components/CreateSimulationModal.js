import React, { useState } from 'react';
import './CreateSimulationModal.css';

function CreateSimulationModal({ templates, onClose, onCreate }) {
  const [name, setName] = useState('');
  const [selectedTemplate, setSelectedTemplate] = useState('saas-startup');
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (!name.trim()) {
      setError('Please enter a simulation name');
      return;
    }

    if (!/^[a-z0-9-]+$/.test(name)) {
      setError('Name must contain only lowercase letters, numbers, and hyphens');
      return;
    }

    onCreate(name, selectedTemplate);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Create New Simulation</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="name">Simulation Name</label>
            <input
              id="name"
              type="text"
              value={name}
              onChange={(e) => {
                setName(e.target.value);
                setError('');
              }}
              placeholder="my-company"
              autoFocus
            />
            {error && <span className="error-message">{error}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="template">Template</label>
            <select
              id="template"
              value={selectedTemplate}
              onChange={(e) => setSelectedTemplate(e.target.value)}
            >
              {templates.map(template => (
                <option key={template.id} value={template.id}>
                  {template.name} - {template.description}
                </option>
              ))}
            </select>
          </div>

          <div className="template-info">
            {templates.find(t => t.id === selectedTemplate) && (
              <>
                <div className="info-item">
                  <span>Size:</span>
                  <strong>{templates.find(t => t.id === selectedTemplate).size}</strong>
                </div>
                <div className="info-item">
                  <span>Employees:</span>
                  <strong>{templates.find(t => t.id === selectedTemplate).employees}</strong>
                </div>
              </>
            )}
          </div>

          <div className="modal-actions">
            <button type="button" className="cancel-btn" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="submit-btn">
              Create Simulation
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default CreateSimulationModal;
