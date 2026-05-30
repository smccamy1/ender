# Modular Simulation Framework Design

## Overview
Extend the base organization simulator with pluggable modules for domain-specific testing scenarios (security, marketing, business process, etc.).

## Architecture

### 1. Module System Structure

```
simulator/
├── modules/
│   ├── __init__.py
│   ├── base_module.py           # Base module interface
│   ├── registry.py               # Module registry and loader
│   ├── security/                 # Security testing module
│   │   ├── __init__.py
│   │   ├── module.py            # SecurityModule implementation
│   │   ├── scenarios/           # Attack scenarios
│   │   │   ├── account_takeover.py
│   │   │   ├── phishing.py
│   │   │   ├── credential_stuffing.py
│   │   │   └── brute_force.py
│   │   ├── controls/            # Defense controls
│   │   │   ├── identity_validation.py
│   │   │   ├── waf.py
│   │   │   ├── mfa.py
│   │   │   └── rate_limiting.py
│   │   └── agents/              # Security-specific agents
│   │       ├── attack_agent.py
│   │       └── defense_agent.py
│   ├── marketing/               # Future: Marketing module
│   └── business_process/        # Future: Business process module
```

### 2. Module Lifecycle

**Module Discovery & Registration**
- Modules self-register on import
- Each module declares:
  - Required simulation components (auth system, user database, etc.)
  - Tech stack extensions (WAF, MFA provider, etc.)
  - Configuration schema

**Simulation Enhancement**
- During creation: User selects modules to enable
- Module extends simulation with:
  - Additional tech stack components
  - Extra data structures (user credentials, attack logs)
  - Monitoring endpoints
  - Test scenarios

**Module Execution**
- Modules run independently of base simulation
- Can query/modify simulation state
- Generate scenario-specific reports

### 3. Security Module Design

#### Module Configuration
```yaml
# simulations/test-banking/modules/security.yaml
enabled: true
scenarios:
  account_takeover:
    enabled: true
    attack_vectors:
      - phishing: weight: 0.3
      - credential_stuffing: weight: 0.2
      - brute_force: weight: 0.15
      - session_hijacking: weight: 0.15
      - social_engineering: weight: 0.2
    
controls:
  identity_validation:
    provider: "Transmit Security"
    enabled: true
    detection_rate: 0.85
  
  waf:
    provider: "Cloudflare"
    enabled: true
    rules:
      - rate_limiting: 100/min
      - geo_blocking: true
      - bot_detection: true
  
  mfa:
    enabled: true
    methods: ["totp", "sms", "push"]
    enrollment_rate: 0.65  # 65% of users have MFA
  
  session_management:
    timeout: 3600  # seconds
    concurrent_sessions: 3
```

#### Tech Stack Extensions
Security module automatically adds:
- **Identity Validation Service**: Transmit Security, Auth0 Risk Engine
- **WAF**: Cloudflare, AWS WAF, Akamai
- **SIEM**: Splunk, DataDog Security
- **Fraud Detection**: Sift, Forter

#### Data Model Extensions
```python
# Added to simulation data
security_context = {
    "users": [
        {
            "id": "user_123",
            "email": "john@company.com",
            "credentials": {
                "password_hash": "...",
                "last_password_change": "2025-01-15",
                "compromised": false
            },
            "mfa_enabled": true,
            "mfa_methods": ["totp"],
            "login_history": [...],
            "risk_score": 0.15
        }
    ],
    "sessions": [...],
    "attack_logs": [...],
    "control_events": [...]
}
```

### 4. Attack Scenario Implementation

#### Account Takeover Scenario
```python
class AccountTakeoverScenario:
    """Simulates various account takeover attack vectors"""
    
    def __init__(self, simulation, config):
        self.simulation = simulation
        self.config = config
        self.attack_vectors = self._load_attack_vectors()
        
    def run(self, duration_minutes: int):
        """Run ATO attacks for specified duration"""
        results = {
            "attacks_attempted": 0,
            "attacks_successful": 0,
            "attacks_blocked": 0,
            "controls_triggered": [],
            "timeline": []
        }
        
        # Simulate attack waves
        for wave in self._generate_attack_waves(duration_minutes):
            vector = self._select_attack_vector()
            target = self._select_target_user()
            
            # Execute attack
            attack_result = vector.execute(target, self.simulation)
            
            # Check controls
            control_results = self._evaluate_controls(attack_result)
            
            # Record results
            results = self._update_results(results, attack_result, control_results)
        
        return results
```

#### Attack Vectors

**Phishing**
- Email phishing campaigns targeting employees
- Success rate based on user training, email security
- Generates phishing emails, landing pages
- Simulates credential capture

**Credential Stuffing**
- Uses leaked credential databases
- Tests against login endpoints
- Success based on password reuse rate
- Triggers rate limiting, bot detection

**Brute Force**
- Automated login attempts
- Dictionary attacks, common passwords
- Blocked by rate limiting, account lockout
- CAPTCHA challenges

### 5. Control Effectiveness

Each control has:
- **Detection Rate**: % of attacks it can detect
- **False Positive Rate**: % of legitimate actions flagged
- **Response Time**: Delay in blocking attack
- **Cost**: Monthly cost per user

Example:
```python
controls = {
    "identity_validation": {
        "detection_rates": {
            "phishing": 0.85,
            "credential_stuffing": 0.92,
            "brute_force": 0.78
        },
        "false_positive_rate": 0.02,
        "response_time_ms": 150,
        "cost_per_user_per_month": 0.15
    }
}
```

### 6. API Endpoints

```
# Module Management
GET    /api/modules                      # List available modules
GET    /api/modules/{module_id}          # Get module details
POST   /api/simulations/{sim}/modules    # Enable module for simulation

# Security Module
GET    /api/simulations/{sim}/security                    # Security status
POST   /api/simulations/{sim}/security/scenarios          # List scenarios
POST   /api/simulations/{sim}/security/scenarios/{id}/run # Run scenario
GET    /api/simulations/{sim}/security/reports            # Get results

# Attack simulation
POST   /api/simulations/{sim}/security/attack
{
  "scenario": "account_takeover",
  "vector": "phishing",
  "intensity": "medium",
  "duration_minutes": 60
}

# Control management
GET    /api/simulations/{sim}/security/controls
POST   /api/simulations/{sim}/security/controls/{id}/enable
POST   /api/simulations/{sim}/security/controls/{id}/configure
```

### 7. UI Components

**Module Selection (Template Creator)**
- Checkboxes for available modules
- Module-specific configuration panels
- Preview of tech stack additions

**Security Dashboard Tab**
- Current security posture
- Active controls
- Recent attack simulations
- Risk metrics

**Scenario Runner**
- Select attack scenario
- Configure parameters (intensity, duration, vectors)
- Run simulation
- View live results

**Results Visualization**
- Attack timeline
- Success/failure rates
- Control effectiveness
- Cost analysis
- Recommendations

### 8. Benefits of This Design

✅ **Modularity**: Each module is self-contained
✅ **Extensibility**: Easy to add new modules/scenarios
✅ **Flexibility**: Modules can be enabled/disabled per simulation
✅ **Isolation**: Module code doesn't pollute core simulator
✅ **Reusability**: Modules work across different simulation types
✅ **Testing**: Modules can be tested independently

### 9. Implementation Phases

**Phase 1: Module Framework** (Foundation)
- BaseModule interface
- Module registry
- Configuration system
- API endpoints

**Phase 2: Security Module Core**
- SecurityModule implementation
- Tech stack extensions
- Data model extensions
- Basic attack/control framework

**Phase 3: Account Takeover Scenarios**
- Implement 5 attack vectors
- Implement 5 defense controls
- Scenario execution engine
- Results collection

**Phase 4: Security UI**
- Module selection in template creator
- Security dashboard tab
- Scenario runner
- Results visualization

**Phase 5: Additional Modules**
- Marketing module (A/B testing, campaigns)
- Business process module (workflow testing)
- Compliance module (audit simulation)

### 10. Example Usage

```python
# Create simulation with security module
sim = orchestrator.create_simulation(
    name="test-ato",
    template="saas-startup",
    modules={
        "security": {
            "scenarios": ["account_takeover"],
            "controls": ["identity_validation", "waf", "mfa"]
        }
    }
)

# Run attack scenario
results = security_module.run_scenario(
    simulation="test-ato",
    scenario="account_takeover",
    config={
        "duration_minutes": 60,
        "intensity": "high",
        "vectors": ["phishing", "credential_stuffing"]
    }
)

# Analyze results
print(f"Attacks: {results.attacks_attempted}")
print(f"Blocked: {results.attacks_blocked} ({results.block_rate}%)")
print(f"Cost: ${results.control_cost_monthly}")
print(f"ROI: {results.roi_months} months to break even")
```

## Next Steps

Ready to implement? We can start with:
1. **Module framework basics** (BaseModule, registry)
2. **Security module structure** (folder setup)
3. **First attack scenario** (phishing)
4. **First control** (identity validation)

This will give us a working proof-of-concept that can be expanded.
