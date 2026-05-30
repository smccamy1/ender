# Usage Guide

## 🔑 First Time Setup - Configure API Key

**Before creating simulations, you need to configure your AI API key:**

### Quick Setup (Recommended)
```bash
./configure-api.sh
```
This interactive script will guide you through setting up your OpenAI or Anthropic API key.

### Manual Setup
Edit the `.env` file and add your API key:
```bash
nano .env
# or
code .env
```

Replace `your_openai_api_key_here` with your actual key from:
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/

---

## Quick Command Reference

### Option 1: Using the wrapper script (easiest)
```bash
./sim create retailer1 --template enterprise-retail
./sim start retailer1
./sim test retailer1 --agent customer-experience
./sim stop retailer1
./sim delete retailer1
```

### Option 2: Activate venv first (recommended)
```bash
# Activate once per terminal session
source venv/bin/activate

# Then run commands normally
python -m simulator create retailer1 --template enterprise-retail
python -m simulator start retailer1
python -m simulator test retailer1 --agent customer-experience
python -m simulator stop retailer1
python -m simulator delete retailer1
```

### Option 3: Using the activate helper
```bash
# Activate with helper script
source activate.sh

# Then run commands
python -m simulator create retailer1 --template enterprise-retail
```

## Common Commands

```bash
# List all available commands
./sim --help

# Create a simulation (CORRECT SYNTAX - name is a positional argument)
./sim create mycompany --template saas-startup

# Create with custom settings
./sim create techcorp --template tech-company --size large --industry saas

# Start a simulation
./sim start mycompany

# Get simulation info
./sim info mycompany

# List all simulations
./sim list

# Test a simulation
./sim test mycompany --agent customer-experience
./sim test mycompany --agent authentication

# Stop a simulation
./sim stop mycompany

# Delete a simulation
./sim delete mycompany --force
```

## Available Templates

Currently implemented:
- `saas-startup` - Small SaaS startup (~35 employees)
- `enterprise-retail` - Large retail organization (~7,500 employees)

Planned for future releases:
- `financial-services` - Financial institution (~2,000 employees)
- `healthcare-provider` - Healthcare organization (~3,500 employees)
- `tech-company` - Medium tech company (~250 employees)
- `ecommerce` - E-commerce business (~180 employees)

## Testing Agents

- `customer-experience` - Tests user journeys and UX
- `authentication` - Tests auth and security
- `integration` - Tests API integrations
- `security` - Security scanning

## Troubleshooting

### "Command not found"
Make sure you've activated the virtual environment:
```bash
source venv/bin/activate
```

### "Module not found"
Install dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Using wrong syntax
The correct syntax is:
```bash
python -m simulator create NAME --template TEMPLATE
```
Example:
```bash
python -m simulator create retailer1 --template enterprise-retail
```
NOT:
```bash
python -m simulator --template TEMPLATE --name NAME  # ❌ Wrong!
python -m simulator create --name NAME --template TEMPLATE  # ❌ Wrong!
```

## More Information

- Full documentation: `cat GETTING_STARTED.md`
- Quick reference: `cat QUICK_REFERENCE.md`
- Architecture: `cat ARCHITECTURE.md`
