# Getting Started with Organization Simulator

Welcome! This guide will walk you through setting up and creating your first simulated organization.

---

## 📋 Prerequisites

Before you begin, ensure you have:

- **Python 3.9+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 16+** - [Download Node.js](https://nodejs.org/)
- **Docker Desktop** - [Download Docker](https://www.docker.com/products/docker-desktop/) (for running real services)
- **Git** - [Download Git](https://git-scm.com/downloads/)

### Verify Installation

```bash
python --version  # Should show 3.9 or higher
node --version    # Should show 16 or higher
docker --version  # Should show Docker version
```

---

## 🚀 Step 1: Clone and Install

### Clone the Repository

```bash
git clone <repository-url>
cd Simulator
```

### Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Install Dashboard Dependencies

```bash
cd dashboard
npm install
cd ..
```

---

## 🔑 Step 2: Configure API Keys

The simulator uses AI agents to generate realistic organizations. You'll need an API key from OpenAI or Anthropic.

### Option 1: Quick Setup (Recommended)

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your key
nano .env  # or use your favorite editor
```

### Option 2: Manual Configuration

Create a `.env` file in the project root:

```bash
# OpenAI (Recommended)
OPENAI_API_KEY=your_openai_api_key_here

# OR use Anthropic
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Default model
DEFAULT_AI_MODEL=gpt-4
```

### Get API Keys

- **OpenAI**: [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- **Anthropic**: [https://console.anthropic.com/settings/keys](https://console.anthropic.com/settings/keys)

---

## 🎯 Step 3: Start the Application

You'll need **two terminals** open:

### Terminal 1: Backend Server

```bash
# Make sure venv is activated
source venv/bin/activate

# Start FastAPI backend
python -m uvicorn dashboard.server:app --host 0.0.0.0 --port 8080 --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8080
INFO:     Application startup complete
```

### Terminal 2: Frontend Dashboard

```bash
cd dashboard
npm start
```

The dashboard will open automatically at **http://localhost:3000**

---

## 🏢 Step 4: Create Your First Simulation

### Option A: Using the Web Dashboard (Easiest)

1. Open **http://localhost:3000** in your browser
2. Click **"Create New Simulation"**
3. Choose a template (try "SaaS Startup" for your first one)
4. Enter a name like `my-first-company`
5. Click **Create**

The dashboard will:
- Generate org structure (departments, employees)
- Create tech stack (Docker services, databases)
- Generate business domains and data
- Set up Docker Compose configuration

This takes about 2-3 minutes.

### Option B: Using CLI

```bash
# Create from template
python -m simulator create --template saas-startup --name my-first-company

# Or create with custom parameters
python -m simulator create \
  --name tech-startup \
  --template saas-startup \
  --size 50 \
  --industry "Software Development"
```

---

## 🚦 Step 5: Start Your Simulation

### Using Dashboard

1. Find your simulation in the dashboard
2. Click the **"Start"** button
3. Watch services start up in real-time

### Using CLI

```bash
python -m simulator start my-first-company
```

Docker will start containers for:
- **Data Bridge API** - REST API for company data
- **Web Application** - Employee portal
- **Database** - PostgreSQL with sample data
- **Cache** - Redis for sessions

Wait for "✅ All services healthy" message.

---

## 🎨 Step 6: Explore Your Simulation

### Web Dashboard

Navigate through the tabs:
- **Overview** - Company statistics and metrics
- **Org Chart** - Visual organization hierarchy
- **Tech Stack** - Technology components
- **Business Domains** - Data models
- **Security** - Security testing module (if enabled)

### Access Services

Once started, your services are available at:

```bash
# Data Bridge API
curl http://localhost:8090/api/health
curl http://localhost:8090/api/employees

# API Documentation
open http://localhost:8090/docs

# Web Application
open http://localhost:8081
```

### Monitor Resources

In the dashboard, you'll see real-time:
- CPU usage per container
- Memory consumption
- Network traffic
- Service health status

---

## 🧪 Step 7: Test Your Simulation

### Using Dashboard

1. Click the **"Test"** dropdown
2. Select test type (Integration or Performance)
3. View results in the modal

### Using CLI

```bash
# Run integration tests
python -m simulator test my-first-company --agent integration

# Run performance tests
python -m simulator test my-first-company --agent performance

# Run all tests
python -m simulator test my-first-company
```

---

## 🛑 Step 8: Stop and Clean Up

### Stop Services

**Dashboard**: Click the "Stop" button

**CLI**:
```bash
python -m simulator stop my-first-company
```

### Get Information

```bash
# View simulation details
python -m simulator info my-first-company

# List all simulations
python -m simulator list
```

### Delete Simulation

**Dashboard**: Click "Delete" and confirm

**CLI**:
```bash
python -m simulator delete my-first-company --force
```

---

## 🎓 What's Next?

### Explore Templates

Try different organization types:

```bash
# Small SaaS startup (~35 employees)
python -m simulator create --template saas-startup --name startup

# Large enterprise (~7,500 employees)
python -m simulator create --template enterprise-retail --name retail

# Financial services (~2,000 employees)
python -m simulator create --template financial-services --name finco

# Healthcare provider (~3,500 employees)
python -m simulator create --template healthcare-provider --name hospital
```

### Enable Security Module

Add security testing capabilities:

```bash
python -m simulator create \
  --template saas-startup \
  --name secure-company \
  --modules security
```

### Clone and Modify

Create variations:

```bash
# Clone existing simulation
python -m simulator clone my-first-company --new-name variant-1

# Clone with scaling
python -m simulator clone my-first-company --new-name bigger-company --scale 2.0
```

### Export and Share

```bash
# Export to archive
python -m simulator export my-first-company --output ~/exports/

# Import from archive
python -m simulator import ~/exports/my-first-company.tar.gz
```

---

## 📚 Learn More

- **[USAGE.md](USAGE.md)** - Detailed command reference
- **[FEATURES.md](FEATURES.md)** - Complete feature list
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - How it works
- **[examples/](examples/)** - Code examples

---

## 🐛 Troubleshooting

### Services Won't Start

```bash
# Check Docker is running
docker ps

# Check port availability
lsof -i :8080  # Backend
lsof -i :3000  # Frontend
lsof -i :8090  # Data Bridge

# Restart Docker
docker restart $(docker ps -aq)
```

### API Key Issues

```bash
# Verify .env file exists
cat .env

# Check format (no quotes, no spaces)
OPENAI_API_KEY=sk-...

# Test API key
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('OPENAI_API_KEY'))"
```

### Dashboard Won't Load

```bash
# Clear npm cache
cd dashboard
rm -rf node_modules package-lock.json
npm install

# Try different port
PORT=3001 npm start
```

### Import Errors

```bash
# Ensure venv is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

## 💡 Tips for Success

1. **Start Small** - Use the SaaS Startup template first
2. **Monitor Resources** - Docker uses significant RAM, close other apps
3. **Use the Dashboard** - Visual interface is easier than CLI
4. **Test Regularly** - Run tests to ensure services work correctly
5. **Read Examples** - Check [examples/complete_workflow.py](examples/complete_workflow.py)

---

## ✅ Quick Command Checklist

```bash
# Setup (once)
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd dashboard && npm install && cd ..
cp .env.example .env  # Then add API key

# Every session (two terminals)
# Terminal 1:
python -m uvicorn dashboard.server:app --port 8080 --reload

# Terminal 2:
cd dashboard && npm start

# Create and use
python -m simulator create --template saas-startup --name demo
python -m simulator start demo
python -m simulator test demo --agent integration
python -m simulator info demo
python -m simulator stop demo
```

---

## 🤝 Need Help?

- **Issues**: Open an issue on GitHub
- **Questions**: Check [README.md FAQ](README.md)
- **Examples**: See [examples/](examples/)
- **Advanced**: Read [ARCHITECTURE.md](ARCHITECTURE.md)

---

**Congratulations! 🎉 You're now ready to create and manage realistic organization simulations.**

Last Updated: November 26, 2025
