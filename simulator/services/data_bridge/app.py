"""
Data Bridge Service
-------------------
Exposes simulation data via REST API for security testing.

This service reads from the simulation's data and provides endpoints
that can be attacked during security scenarios.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os
from pathlib import Path
import jwt
from datetime import datetime, timedelta
from functools import wraps

app = Flask(__name__)
CORS(app)

# Configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
SIMULATION_NAME = os.environ.get('SIMULATION_NAME', 'security-demo')
SIMULATION_PATH = Path(f'/simulations/{SIMULATION_NAME}')

# In-memory tracking for attack detection
login_attempts = {}  # {ip: [timestamp1, timestamp2, ...]}
MAX_ATTEMPTS_PER_MINUTE = 5


def load_simulation_data():
    """Load data from simulation.json"""
    sim_file = SIMULATION_PATH / 'simulation.json'
    if not sim_file.exists():
        return {}
    
    with open(sim_file) as f:
        return json.load(f)


def load_users():
    """Load users from metadata"""
    users_file = SIMULATION_PATH / 'metadata' / 'users.json'
    if not users_file.exists():
        return []
    
    with open(users_file) as f:
        data = json.load(f)
        return data.get('users', [])


def track_login_attempt(ip_address):
    """Track login attempts for rate limiting"""
    now = datetime.now()
    
    if ip_address not in login_attempts:
        login_attempts[ip_address] = []
    
    # Remove attempts older than 1 minute
    login_attempts[ip_address] = [
        ts for ts in login_attempts[ip_address]
        if (now - ts).seconds < 60
    ]
    
    # Add current attempt
    login_attempts[ip_address].append(now)
    
    return len(login_attempts[ip_address])


def require_auth(f):
    """Decorator to require JWT authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            request.user = payload
            return f(*args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
    
    return decorated


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'data-bridge',
        'simulation': SIMULATION_NAME
    })


@app.route('/api/users')
@require_auth
def get_users():
    """Get all users (requires authentication)"""
    users = load_users()
    
    # Remove sensitive data
    safe_users = [
        {
            'id': u.get('id'),
            'name': u.get('name'),
            'email': u.get('email'),
            'role': u.get('role'),
            'department': u.get('department')
        }
        for u in users
    ]
    
    return jsonify({'users': safe_users})


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Authenticate user and return JWT token"""
    ip_address = request.remote_addr
    
    # Track login attempt
    attempt_count = track_login_attempt(ip_address)
    
    # Simple rate limiting
    if attempt_count > MAX_ATTEMPTS_PER_MINUTE:
        return jsonify({
            'error': 'Too many login attempts',
            'retry_after': 60
        }), 429
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid request'}), 400
    
    email = data.get('email', '').lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    # Find user
    users = load_users()
    user = next((u for u in users if u.get('email', '').lower() == email), None)
    
    if not user:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Check password (in real sim, passwords are in security_data)
    security_data = user.get('security_data', {})
    stored_password = security_data.get('password')
    
    if stored_password != password:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Generate JWT token
    token_payload = {
        'user_id': user.get('id'),
        'email': user.get('email'),
        'role': user.get('role'),
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    
    token = jwt.encode(token_payload, SECRET_KEY, algorithm='HS256')
    
    return jsonify({
        'success': True,
        'token': token,
        'user': {
            'id': user.get('id'),
            'name': user.get('name'),
            'email': user.get('email'),
            'role': user.get('role')
        }
    })


@app.route('/api/simulation')
@require_auth
def get_simulation():
    """Get simulation metadata"""
    sim_data = load_simulation_data()
    
    return jsonify({
        'name': sim_data.get('name'),
        'template': sim_data.get('template'),
        'size': sim_data.get('size'),
        'industry': sim_data.get('industry'),
        'organization': sim_data.get('organization', {}).get('name')
    })


@app.route('/api/stats')
def get_stats():
    """Get public statistics"""
    users = load_users()
    sim_data = load_simulation_data()
    
    return jsonify({
        'user_count': len(users),
        'organization': sim_data.get('organization', {}).get('name'),
        'industry': sim_data.get('industry'),
        'recent_login_attempts': sum(len(attempts) for attempts in login_attempts.values())
    })


if __name__ == '__main__':
    print(f"🔗 Data Bridge starting for simulation: {SIMULATION_NAME}")
    print(f"📂 Loading data from: {SIMULATION_PATH}")
    
    # Verify simulation exists
    if not SIMULATION_PATH.exists():
        print(f"⚠️  Warning: Simulation path does not exist: {SIMULATION_PATH}")
    
    app.run(host='0.0.0.0', port=8090, debug=True)
