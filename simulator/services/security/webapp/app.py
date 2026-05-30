"""
Security Web App
----------------
A simple login page that can be attacked during security testing.
"""

from flask import Flask, render_template, jsonify, request, redirect
import os

app = Flask(__name__)

ORG_NAME = os.environ.get('ORG_NAME', 'Simulation Corp')


@app.route('/')
def index():
    """Main login page"""
    return render_template('login.html', ORG_NAME=ORG_NAME)


@app.route('/dashboard')
def dashboard():
    """Protected dashboard (requires authentication)"""
    # In a real app, this would check for valid JWT token
    token = request.cookies.get('auth_token') or request.args.get('token')
    
    if not token:
        return redirect('/')
    
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 50px auto;
                padding: 20px;
            }
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                border-radius: 10px;
                margin-bottom: 30px;
            }
            .card {
                background: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 20px;
                margin-bottom: 20px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }
            .btn {
                background: #667eea;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🎉 Welcome to Dashboard</h1>
            <p>You successfully logged in!</p>
        </div>
        
        <div class="card">
            <h2>📊 Your Information</h2>
            <p>Authentication successful. This is a protected area.</p>
            <p id="userInfo"></p>
        </div>
        
        <div class="card">
            <h2>🔒 Security Status</h2>
            <p>✅ Session active</p>
            <p>✅ Multi-factor authentication enabled</p>
            <p>✅ Protected by WAF</p>
        </div>
        
        <button class="btn" onclick="logout()">Logout</button>
        
        <script>
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            document.getElementById('userInfo').innerHTML = `
                <strong>Name:</strong> ${user.name || 'N/A'}<br>
                <strong>Email:</strong> ${user.email || 'N/A'}<br>
                <strong>Role:</strong> ${user.role || 'N/A'}
            `;
            
            function logout() {
                localStorage.removeItem('auth_token');
                localStorage.removeItem('user');
                window.location.href = '/';
            }
        </script>
    </body>
    </html>
    """


@app.route('/health')
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'service': 'security-webapp'
    })


if __name__ == '__main__':
    print(f"🌐 Security Web App starting...")
    print(f"🏢 Organization: {ORG_NAME}")
    app.run(host='0.0.0.0', port=8081, debug=True)
