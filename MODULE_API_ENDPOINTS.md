# Module API Endpoints

## Overview
The simulator now has a complete REST API for managing modules and running security scenarios.

## Endpoints

### 1. List All Modules
**GET** `/api/modules`

Lists all available modules in the system.

**Response:**
```json
{
  "modules": [
    {
      "id": "security",
      "name": "Security Testing Module",
      "version": "1.0.0",
      "description": "Simulates security attacks and defense controls including account takeover, phishing, and fraud detection",
      "scenarios": 4
    }
  ]
}
```

### 2. Get Module Details
**GET** `/api/modules/{module_id}`

Get detailed information about a specific module including available scenarios.

**Example:** `GET /api/modules/security`

**Response:**
```json
{
  "id": "security",
  "name": "Security Testing Module",
  "version": "1.0.0",
  "description": "Simulates security attacks and defense controls...",
  "required_components": [
    "authentication_system",
    "user_database",
    "session_management"
  ],
  "scenarios": [
    {
      "id": "account_takeover",
      "name": "Account Takeover Simulation",
      "description": "Simulate various account takeover attack vectors...",
      "attack_vectors": [
        "phishing",
        "credential_stuffing",
        "brute_force",
        "session_hijacking",
        "social_engineering"
      ],
      "duration_minutes": 60,
      "intensity_levels": ["low", "medium", "high"]
    }
  ]
}
```

### 3. Get Simulation Modules
**GET** `/api/simulations/{name}/modules`

Get modules enabled for a specific simulation.

**Example:** `GET /api/simulations/sec-test/modules`

**Response:**
```json
{
  "simulation": "sec-test",
  "modules": {
    "enabled": ["security"],
    "data": {
      "security": {
        "module_version": "1.0.0",
        "enabled_scenarios": ["account_takeover"],
        "controls": { ... }
      }
    }
  }
}
```

### 4. Get Security Module Status
**GET** `/api/simulations/{name}/security`

Get the security module status including controls, users, and configuration.

**Example:** `GET /api/simulations/sec-test/security`

**Response:**
```json
{
  "simulation": "sec-test",
  "security": {
    "module_version": "1.0.0",
    "enabled_scenarios": ["account_takeover"],
    "controls": {
      "identity_validation": {
        "provider": "Transmit Security",
        "enabled": true,
        "detection_rate": 0.85,
        "response_time_ms": 150,
        "cost_per_user_per_month": 0.15
      },
      "waf": {
        "provider": "Cloudflare",
        "enabled": true,
        "rules": {},
        "cost_per_month": 200
      },
      "mfa": {
        "enabled": true,
        "methods": ["totp", "sms"],
        "enrollment_rate": 0.65,
        "bypass_rate": 0.05
      }
    },
    "users": [
      {
        "id": "001",
        "email": "user@company.com",
        "name": "User Name",
        "credentials": {
          "password_last_changed": "2025-11-26T...",
          "password_strength": "medium",
          "compromised": false,
          "reused_password": true
        },
        "mfa_enabled": true,
        "mfa_methods": ["sms"],
        "login_history": [],
        "risk_score": 0.47,
        "security_training": {
          "completed": false,
          "last_training": "2025-11-26T..."
        }
      }
    ],
    "attack_logs": [],
    "control_events": []
  }
}
```

### 5. List Security Scenarios
**GET** `/api/simulations/{name}/security/scenarios`

List all available security scenarios for a simulation.

**Example:** `GET /api/simulations/sec-test/security/scenarios`

**Response:**
```json
{
  "simulation": "sec-test",
  "scenarios": [
    {
      "id": "account_takeover",
      "name": "Account Takeover Simulation",
      "description": "Simulate various account takeover attack vectors...",
      "attack_vectors": ["phishing", "credential_stuffing", "brute_force", "session_hijacking", "social_engineering"],
      "duration_minutes": 60,
      "intensity_levels": ["low", "medium", "high"]
    },
    {
      "id": "phishing_campaign",
      "name": "Phishing Campaign",
      "description": "Targeted phishing attack simulation",
      "attack_vectors": ["email_phishing", "spear_phishing", "whaling"],
      "duration_minutes": 30,
      "intensity_levels": ["low", "medium", "high"]
    }
  ]
}
```

### 6. Run Security Scenario
**POST** `/api/simulations/{name}/security/scenarios/{scenario_id}/run`

Execute a security scenario with custom parameters.

**Example:** `POST /api/simulations/sec-test/security/scenarios/account_takeover/run`

**Request Body:**
```json
{
  "scenario_id": "account_takeover",
  "params": {
    "intensity": "medium",
    "duration_minutes": 60,
    "attack_vectors": ["phishing", "credential_stuffing", "brute_force"]
  }
}
```

**Response:**
```json
{
  "success": true,
  "simulation": "sec-test",
  "scenario": "account_takeover",
  "results": {
    "scenario": "account_takeover",
    "start_time": "2025-11-26T20:57:02.167663",
    "end_time": "2025-11-26T20:57:02.167701",
    "intensity": "medium",
    "duration_minutes": 60,
    "attack_vectors_enabled": ["phishing", "credential_stuffing", "brute_force"],
    "attacks_attempted": 150,
    "attacks_successful": 12,
    "attacks_blocked": 128,
    "success_rate": 0.08,
    "block_rate": 0.85,
    "controls_triggered": {
      "identity_validation": 89,
      "waf": 45,
      "mfa": 94
    },
    "timeline": [
      {
        "timestamp": "2025-11-26T21:00:00",
        "type": "attack",
        "vector": "phishing",
        "target": "user@company.com",
        "success": false,
        "blocked_by": "identity_validation"
      }
    ],
    "user_impacts": {
      "user@company.com": {
        "attacks_received": 5,
        "compromised": false,
        "risk_score_delta": 0.15
      }
    },
    "total_cost": 1250.50,
    "roi_analysis": {
      "attack_cost_prevented": 138000,
      "control_cost": 1250.50,
      "roi_percentage": 11034.73,
      "cost_per_block": 9.77
    }
  }
}
```

## Creating a Simulation with Modules

To create a simulation with the security module enabled, use the existing simulation creation endpoint:

**POST** `/api/simulations`

**Request Body:**
```json
{
  "name": "my-secure-app",
  "template": "saas-startup",
  "modules": {
    "security": {
      "enabled": true,
      "scenarios": ["account_takeover"],
      "controls": {
        "identity_validation": {
          "enabled": true,
          "detection_rate": 0.85
        },
        "waf": {
          "enabled": true
        },
        "mfa": {
          "enabled": true,
          "enrollment_rate": 0.65
        }
      }
    }
  }
}
```

## Status Codes

- **200 OK**: Successful request
- **404 Not Found**: Simulation or module not found
- **500 Internal Server Error**: Server error during processing

## Notes

- Security data is stored in `simulation.json` under `metadata.modules.data.security`
- Module framework supports hot-loading of new modules
- All endpoints return JSON
- Scenario execution is synchronous and returns results immediately
