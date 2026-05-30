"""
Service Code Templates - Predefined templates for common service types
"""

from typing import Dict, Any


# FastAPI Service Template
FASTAPI_APP_TEMPLATE = """
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

app = FastAPI(
    title="{service_name} API",
    description="{description}",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health Check
@app.get("/health")
async def health_check():
    return {{"status": "healthy", "service": "{service_name}"}}

# Metrics
@app.get("/metrics")
async def metrics():
    return {{
        "requests_total": 0,
        "requests_success": 0,
        "requests_error": 0
    }}

{routes}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port={port})
"""

# Flask Service Template
FLASK_APP_TEMPLATE = """
from flask import Flask, jsonify, request
from flask_cors import CORS
import logging

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({{"status": "healthy", "service": "{service_name}"}}), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return jsonify({{
        "requests_total": 0,
        "requests_success": 0,
        "requests_error": 0
    }}), 200

{routes}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port={port}, debug=True)
"""

# Express.js Service Template
EXPRESS_APP_TEMPLATE = """
const express = require('express');
const cors = require('cors');
const morgan = require('morgan');

const app = express();
const PORT = {port};

// Middleware
app.use(cors());
app.use(express.json());
app.use(morgan('combined'));

// Health Check
app.get('/health', (req, res) => {{
    res.json({{ status: 'healthy', service: '{service_name}' }});
}});

// Metrics
app.get('/metrics', (req, res) => {{
    res.json({{
        requests_total: 0,
        requests_success: 0,
        requests_error: 0
    }});
}});

{routes}

// Error Handler
app.use((err, req, res, next) => {{
    console.error(err.stack);
    res.status(500).json({{ error: 'Something went wrong!' }});
}});

app.listen(PORT, () => {{
    console.log(`{service_name} API listening on port ${{PORT}}`);
}});
"""

# React Frontend Template
REACT_APP_TEMPLATE = """
import React, {{ useState, useEffect }} from 'react';
import './App.css';

function App() {{
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const API_URL = process.env.REACT_APP_API_URL || '{api_url}';

  useEffect(() => {{
    fetchData();
  }}, []);

  const fetchData = async () => {{
    try {{
      setLoading(true);
      const response = await fetch(`${{API_URL}}/api/items`);
      if (!response.ok) throw new Error('Failed to fetch');
      const data = await response.json();
      setData(data);
      setError(null);
    }} catch (err) {{
      setError(err.message);
    }} finally {{
      setLoading(false);
    }}
  }};

  if (loading) return <div className="loading">Loading...</div>;
  if (error) return <div className="error">Error: {{error}}</div>;

  return (
    <div className="App">
      <header className="App-header">
        <h1>{service_name}</h1>
        <p>Welcome to your simulated application</p>
      </header>
      <main>
        {components}
      </main>
    </div>
  );
}}

export default App;
"""

# Dockerfile Templates
DOCKERFILE_PYTHON_TEMPLATE = """
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

EXPOSE {port}

CMD ["python", "app.py"]
"""

DOCKERFILE_NODE_TEMPLATE = """
FROM node:18-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm ci --only=production

# Copy application
COPY . .

EXPOSE {port}

CMD ["node", "server.js"]
"""

DOCKERFILE_REACT_TEMPLATE = """
# Build stage
FROM node:18-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""

# Docker Compose Template
DOCKER_COMPOSE_TEMPLATE = """
version: '3.8'

services:
{services}

networks:
  {network_name}:
    driver: bridge

volumes:
{volumes}
"""

# Database Templates
POSTGRES_INIT_TEMPLATE = """
-- Initialize PostgreSQL Database
-- Generated for: {service_name}

CREATE DATABASE IF NOT EXISTS {db_name};

\\c {db_name}

{tables}

-- Seed Data
{seed_data}
"""

# Nginx Configuration
NGINX_CONF_TEMPLATE = """
server {{
    listen 80;
    server_name {server_name};

    location / {{
        root /usr/share/nginx/html;
        index index.html;
        try_files $uri $uri/ /index.html;
    }}

    location /api {{
        proxy_pass {api_url};
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }}

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
}}
"""

# Requirements.txt Template
REQUIREMENTS_FASTAPI = """fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-dotenv==1.0.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
redis==5.0.1
requests==2.31.0
"""

REQUIREMENTS_FLASK = """flask==3.0.0
flask-cors==4.0.0
flask-sqlalchemy==3.1.1
psycopg2-binary==2.9.9
redis==5.0.1
python-dotenv==1.0.0
requests==2.31.0
gunicorn==21.2.0
"""

# Package.json Template
PACKAGE_JSON_EXPRESS = """{{
  "name": "{service_name}",
  "version": "1.0.0",
  "description": "{description}",
  "main": "server.js",
  "scripts": {{
    "start": "node server.js",
    "dev": "nodemon server.js",
    "test": "jest"
  }},
  "dependencies": {{
    "express": "^4.18.2",
    "cors": "^2.8.5",
    "morgan": "^1.10.0",
    "dotenv": "^16.3.1",
    "pg": "^8.11.3",
    "redis": "^4.6.10"
  }},
  "devDependencies": {{
    "nodemon": "^3.0.1",
    "jest": "^29.7.0"
  }}
}}
"""

PACKAGE_JSON_REACT = """{{
  "name": "{service_name}",
  "version": "1.0.0",
  "private": true,
  "dependencies": {{
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.18.0",
    "axios": "^1.6.0"
  }},
  "scripts": {{
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  }},
  "eslintConfig": {{
    "extends": ["react-app"]
  }},
  "browserslist": {{
    "production": [">0.2%", "not dead", "not op_mini all"],
    "development": ["last 1 chrome version", "last 1 firefox version", "last 1 safari version"]
  }}
}}
"""

# README Template
README_TEMPLATE = """# {service_name}

{description}

## Getting Started

### Prerequisites

{prerequisites}

### Installation

```bash
{install_commands}
```

### Configuration

{config_instructions}

### Running

```bash
{run_commands}
```

### API Documentation

{api_docs}

## Testing

```bash
{test_commands}
```

## Deployment

{deployment_instructions}

## Architecture

{architecture_notes}
"""


# Template getter functions
def get_template(template_name: str) -> str:
    """Get a template by name"""
    templates = {
        'fastapi': FASTAPI_APP_TEMPLATE,
        'flask': FLASK_APP_TEMPLATE,
        'express': EXPRESS_APP_TEMPLATE,
        'react': REACT_APP_TEMPLATE,
        'dockerfile_python': DOCKERFILE_PYTHON_TEMPLATE,
        'dockerfile_node': DOCKERFILE_NODE_TEMPLATE,
        'dockerfile_react': DOCKERFILE_REACT_TEMPLATE,
        'docker_compose': DOCKER_COMPOSE_TEMPLATE,
        'postgres_init': POSTGRES_INIT_TEMPLATE,
        'nginx_conf': NGINX_CONF_TEMPLATE,
        'requirements_fastapi': REQUIREMENTS_FASTAPI,
        'requirements_flask': REQUIREMENTS_FLASK,
        'package_express': PACKAGE_JSON_EXPRESS,
        'package_react': PACKAGE_JSON_REACT,
        'readme': README_TEMPLATE
    }
    return templates.get(template_name, '')


def fill_template(template: str, **kwargs) -> str:
    """Fill a template with provided values"""
    return template.format(**kwargs)
