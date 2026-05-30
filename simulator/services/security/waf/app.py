"""
WAF Proxy Service
-----------------
Simulates a Web Application Firewall (like Cloudflare WAF).

Features:
- Rate limiting (configurable requests per minute)
- Bot detection (User-Agent analysis)
- IP blocking for suspicious activity
- Request logging
"""

from flask import Flask, request, Response, jsonify
import requests
from datetime import datetime, timedelta
from collections import defaultdict
import re
import os

app = Flask(__name__)

# Configuration
BACKEND_URL = os.environ.get('BACKEND_URL', 'http://webapp:8081')
RATE_LIMIT = int(os.environ.get('RATE_LIMIT', '100'))  # requests per minute
BOT_DETECTION = os.environ.get('BOT_DETECTION', 'true').lower() == 'true'

# In-memory tracking
request_counts = defaultdict(list)  # {ip: [timestamp1, timestamp2, ...]}
blocked_ips = {}  # {ip: block_until_timestamp}
attack_patterns = []  # List of detected attacks

# Suspicious patterns
SUSPICIOUS_USER_AGENTS = [
    'curl', 'wget', 'python-requests', 'bot', 'crawler', 'spider',
    'scraper', 'scanner', 'automated'
]

SQL_INJECTION_PATTERNS = [
    r"(\bunion\b.*\bselect\b)",
    r"(\bor\b\s+1\s*=\s*1)",
    r"(\bdrop\b\s+\btable\b)",
    r"(';.*--)",
    r"(<script|javascript:)"
]


def is_ip_blocked(ip):
    """Check if IP is currently blocked"""
    if ip in blocked_ips:
        if datetime.now() < blocked_ips[ip]:
            return True
        else:
            del blocked_ips[ip]
    return False


def check_rate_limit(ip):
    """Check if IP has exceeded rate limit"""
    now = datetime.now()
    
    # Remove requests older than 1 minute
    request_counts[ip] = [
        ts for ts in request_counts[ip]
        if (now - ts).seconds < 60
    ]
    
    # Add current request
    request_counts[ip].append(now)
    
    count = len(request_counts[ip])
    
    if count > RATE_LIMIT:
        # Block for 5 minutes
        blocked_ips[ip] = now + timedelta(minutes=5)
        log_attack(ip, 'rate_limit_exceeded', f'{count} requests in 1 minute')
        return False
    
    return True


def check_bot_detection(user_agent):
    """Check if User-Agent looks suspicious"""
    if not BOT_DETECTION:
        return True
    
    if not user_agent:
        return False
    
    user_agent_lower = user_agent.lower()
    
    for pattern in SUSPICIOUS_USER_AGENTS:
        if pattern in user_agent_lower:
            return False
    
    return True


def check_sql_injection(data):
    """Check for SQL injection patterns in request data"""
    if not data:
        return True
    
    data_str = str(data).lower()
    
    for pattern in SQL_INJECTION_PATTERNS:
        if re.search(pattern, data_str, re.IGNORECASE):
            return False
    
    return True


def log_attack(ip, attack_type, details):
    """Log detected attack"""
    attack_patterns.append({
        'timestamp': datetime.now().isoformat(),
        'ip': ip,
        'type': attack_type,
        'details': details
    })
    
    # Keep only last 1000 attacks
    if len(attack_patterns) > 1000:
        attack_patterns.pop(0)
    
    print(f"🚨 Attack detected: {attack_type} from {ip} - {details}")


@app.before_request
def waf_check():
    """WAF protection - runs before every request"""
    ip = request.remote_addr
    user_agent = request.headers.get('User-Agent', '')
    
    # Check if IP is blocked
    if is_ip_blocked(ip):
        return jsonify({
            'error': 'Access denied',
            'reason': 'IP temporarily blocked',
            'retry_after': 300
        }), 403
    
    # Rate limiting
    if not check_rate_limit(ip):
        return jsonify({
            'error': 'Rate limit exceeded',
            'retry_after': 300
        }), 429
    
    # Bot detection
    if not check_bot_detection(user_agent):
        log_attack(ip, 'bot_detected', user_agent)
        blocked_ips[ip] = datetime.now() + timedelta(minutes=5)
        return jsonify({
            'error': 'Access denied',
            'reason': 'Automated traffic detected'
        }), 403
    
    # SQL injection check
    if request.method in ['POST', 'PUT'] and request.data:
        try:
            data = request.get_json(silent=True) or {}
            if not check_sql_injection(data):
                log_attack(ip, 'sql_injection', str(data))
                blocked_ips[ip] = datetime.now() + timedelta(minutes=15)
                return jsonify({
                    'error': 'Access denied',
                    'reason': 'Malicious request detected'
                }), 403
        except:
            pass


@app.route('/waf/stats')
def waf_stats():
    """Get WAF statistics"""
    return jsonify({
        'total_requests': sum(len(reqs) for reqs in request_counts.values()),
        'active_ips': len(request_counts),
        'blocked_ips': len(blocked_ips),
        'detected_attacks': len(attack_patterns),
        'recent_attacks': attack_patterns[-10:] if attack_patterns else [],
        'config': {
            'rate_limit': RATE_LIMIT,
            'bot_detection': BOT_DETECTION
        }
    })


@app.route('/health')
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'service': 'waf-proxy',
        'backend': BACKEND_URL
    })


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def proxy(path):
    """Proxy all requests to backend after WAF checks"""
    # Build backend URL
    url = f"{BACKEND_URL}/{path}"
    if request.query_string:
        url += f"?{request.query_string.decode()}"
    
    try:
        # Forward request to backend
        resp = requests.request(
            method=request.method,
            url=url,
            headers={k: v for k, v in request.headers if k.lower() != 'host'},
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False,
            timeout=30
        )
        
        # Build response
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(k, v) for k, v in resp.raw.headers.items() if k.lower() not in excluded_headers]
        
        response = Response(resp.content, resp.status_code, headers)
        return response
        
    except requests.exceptions.RequestException as e:
        print(f"Error proxying request: {e}")
        return jsonify({
            'error': 'Backend unavailable',
            'details': str(e)
        }), 502


if __name__ == '__main__':
    print(f"🛡️  WAF Proxy starting...")
    print(f"📍 Backend: {BACKEND_URL}")
    print(f"⚡ Rate limit: {RATE_LIMIT} req/min")
    print(f"🤖 Bot detection: {BOT_DETECTION}")
    app.run(host='0.0.0.0', port=8082, debug=True)
