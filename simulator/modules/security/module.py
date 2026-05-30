"""
Security Module Implementation

Provides account takeover and security testing capabilities
"""

from typing import Dict, Any, List, Optional, Type
from pathlib import Path
from pydantic import BaseModel, Field
from simulator.modules.base_module import BaseModule, ServiceDefinition, ExecutionMode
from simulator.modules.registry import register_module


@register_module
class SecurityModule(BaseModule):
    """Security testing and simulation module"""
    
    @property
    def module_id(self) -> str:
        return "security"
    
    @property
    def module_name(self) -> str:
        return "Security Testing Module"
    
    @property
    def module_version(self) -> str:
        return "1.0.0"
    
    @property
    def description(self) -> str:
        return "Simulates security attacks and defense controls including account takeover, phishing, and fraud detection"
    
    def get_required_components(self) -> List[str]:
        """Security module requires auth and user management"""
        return [
            'authentication_system',
            'user_database',
            'session_management'
        ]
    
    def get_tech_stack_extensions(self) -> List[Dict[str, Any]]:
        """Add security-specific tech stack components"""
        extensions = []
        
        # Identity validation service
        if self.config.get('controls', {}).get('identity_validation', {}).get('enabled'):
            provider = self.config['controls']['identity_validation'].get('provider', 'Transmit Security')
            extensions.append({
                'name': provider,
                'category': 'auth',
                'description': 'Identity validation and risk-based authentication',
                'version': '1.0',
                'config': {
                    'detection_rate': self.config['controls']['identity_validation'].get('detection_rate', 0.85),
                    'false_positive_rate': 0.02
                }
            })
        
        # WAF
        if self.config.get('controls', {}).get('waf', {}).get('enabled'):
            provider = self.config['controls']['waf'].get('provider', 'Cloudflare')
            extensions.append({
                'name': f'{provider} WAF',
                'category': 'other',  # Security infrastructure
                'description': 'Web Application Firewall',
                'version': '1.0',
                'config': {
                    'rate_limiting': self.config['controls']['waf'].get('rules', {}).get('rate_limiting', '100/min'),
                    'bot_detection': True
                }
            })
        
        # SIEM
        if self.config.get('controls', {}).get('siem', {}).get('enabled'):
            extensions.append({
                'name': 'Splunk',
                'category': 'monitoring',
                'description': 'Security Information and Event Management',
                'version': '9.0',
                'config': {
                    'log_retention_days': 90,
                    'real_time_correlation': True
                }
            })
        
        return extensions
    
    def extend_simulation_data(self, simulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add security-specific data structures"""
        
        # Initialize security context
        simulation_data['security'] = {
            'module_version': self.module_version,
            'enabled_scenarios': self.config.get('scenarios', []),  # scenarios is a list
            'controls': self._initialize_controls(),
            'users': self._generate_user_security_data(simulation_data),
            'attack_logs': [],
            'control_events': []
        }
        
        return simulation_data
    
    def _initialize_controls(self) -> Dict[str, Any]:
        """Initialize security controls"""
        controls = {}
        
        config_controls = self.config.get('controls', {})
        
        # Identity validation
        if config_controls.get('identity_validation', {}).get('enabled'):
            controls['identity_validation'] = {
                'provider': config_controls['identity_validation'].get('provider', 'Transmit Security'),
                'enabled': True,
                'detection_rate': config_controls['identity_validation'].get('detection_rate', 0.85),
                'response_time_ms': 150,
                'cost_per_user_per_month': 0.15
            }
        
        # WAF
        if config_controls.get('waf', {}).get('enabled'):
            controls['waf'] = {
                'provider': config_controls['waf'].get('provider', 'Cloudflare'),
                'enabled': True,
                'rules': config_controls['waf'].get('rules', {}),
                'cost_per_month': 200
            }
        
        # MFA
        if config_controls.get('mfa', {}).get('enabled'):
            controls['mfa'] = {
                'enabled': True,
                'methods': config_controls['mfa'].get('methods', ['totp', 'sms']),
                'enrollment_rate': config_controls['mfa'].get('enrollment_rate', 0.65),
                'bypass_rate': 0.05  # 5% of users bypass MFA
            }
        
        return controls
    
    def _generate_user_security_data(self, simulation_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate security data for users"""
        import random
        from datetime import datetime, timedelta
        
        users = []
        org = simulation_data.get('organization', {})
        executives = org.get('executives', [])
        
        # Generate security data for executives (they're the users)
        for exec in executives:
            user = {
                'id': exec['id'],
                'email': exec['email'],
                'name': exec['name'],
                'credentials': {
                    'password_last_changed': (datetime.now() - timedelta(days=random.randint(1, 90))).isoformat(),
                    'password_strength': random.choice(['weak', 'medium', 'strong']),
                    'compromised': random.random() < 0.03,  # 3% chance of compromised credentials
                    'reused_password': random.random() < 0.25  # 25% reuse passwords
                },
                'mfa_enabled': random.random() < self.config.get('controls', {}).get('mfa', {}).get('enrollment_rate', 0.65),
                'mfa_methods': ['totp'] if random.random() < 0.7 else ['sms'],
                'login_history': [],
                'risk_score': round(random.random() * 0.5, 2),  # 0-0.5 risk score
                'security_training': {
                    'completed': random.random() < 0.8,  # 80% completed training
                    'last_training': (datetime.now() - timedelta(days=random.randint(1, 365))).isoformat()
                }
            }
            users.append(user)
        
        return users
    
    def get_available_scenarios(self) -> List[Dict[str, Any]]:
        """Return available security testing scenarios"""
        return [
            {
                'id': 'account_takeover',
                'name': 'Account Takeover Simulation',
                'description': 'Simulate various account takeover attack vectors including phishing, credential stuffing, and brute force',
                'attack_vectors': ['phishing', 'credential_stuffing', 'brute_force', 'session_hijacking', 'social_engineering'],
                'duration_minutes': 60,
                'intensity_levels': ['low', 'medium', 'high']
            },
            {
                'id': 'phishing_campaign',
                'name': 'Phishing Campaign',
                'description': 'Targeted phishing attack simulation',
                'attack_vectors': ['email_phishing', 'spear_phishing', 'whaling'],
                'duration_minutes': 30,
                'intensity_levels': ['low', 'medium', 'high']
            },
            {
                'id': 'credential_stuffing',
                'name': 'Credential Stuffing Attack',
                'description': 'Automated credential stuffing using leaked databases',
                'attack_vectors': ['credential_stuffing'],
                'duration_minutes': 15,
                'intensity_levels': ['medium', 'high']
            },
            {
                'id': 'brute_force',
                'name': 'Brute Force Attack',
                'description': 'Dictionary and brute force login attempts',
                'attack_vectors': ['brute_force'],
                'duration_minutes': 30,
                'intensity_levels': ['low', 'medium', 'high']
            }
        ]
    
    def run_scenario(self, scenario_id: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a security testing scenario"""
        
        scenarios = {
            'account_takeover': self._run_account_takeover,
            'phishing_campaign': self._run_phishing_campaign,
            'credential_stuffing': self._run_credential_stuffing,
            'brute_force': self._run_brute_force
        }
        
        scenario_func = scenarios.get(scenario_id)
        if not scenario_func:
            return {
                'success': False,
                'error': f'Unknown scenario: {scenario_id}'
            }
        
        return scenario_func(params)
    
    def _run_account_takeover(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Run account takeover scenario"""
        from .scenarios.account_takeover import AccountTakeoverScenario
        
        scenario = AccountTakeoverScenario(self.simulation_path, self.config, params)
        return scenario.execute()
    
    def _run_phishing_campaign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Run phishing campaign scenario"""
        # Placeholder for now
        return {
            'success': True,
            'scenario': 'phishing_campaign',
            'message': 'Phishing campaign scenario not yet implemented'
        }
    
    def _run_credential_stuffing(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Run credential stuffing scenario"""
        # Placeholder for now
        return {
            'success': True,
            'scenario': 'credential_stuffing',
            'message': 'Credential stuffing scenario not yet implemented'
        }
    
    def _run_brute_force(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Run brute force scenario"""
        # Placeholder for now
        return {
            'success': True,
            'scenario': 'brute_force',
            'message': 'Brute force scenario not yet implemented'
        }
    
    # === NEW: Enhanced Methods ===
    
    def get_scenario_execution_mode(self, scenario_id: str) -> ExecutionMode:
        """Security scenarios run synchronously (fast execution)"""
        return ExecutionMode.SYNCHRONOUS
    
    def get_services(self) -> List[ServiceDefinition]:
        """
        Define Docker services for real security testing
        
        Returns services only if real_services mode is enabled in config
        """
        if not self.config.get('real_services', {}).get('enabled', False):
            return []
        
        services = []
        simulation_name = self.simulation_data.get('name', 'unknown')
        org_name = self.simulation_data.get('organization', {}).get('name', 'Simulation Corp')
        
        # Data Bridge - exposes simulation data via REST API
        services.append(ServiceDefinition(
            name="data-bridge",
            image="simulator-data-bridge:latest",
            build_context="./simulator/services/data_bridge",
            dockerfile="Dockerfile",
            ports={"8090": "8090"},
            environment={
                "SIMULATION_NAME": simulation_name,
                "SECRET_KEY": "change-this-in-production-12345"
            },
            networks=["sim-network"],
            volumes=[f"./simulations:/simulations:ro"],
            healthcheck="/health"
        ))
        
        # Security Web App - Real login page for testing
        services.append(ServiceDefinition(
            name="security-webapp",
            image="simulator-security-webapp:latest",
            build_context="./simulator/services/security/webapp",
            dockerfile="Dockerfile",
            ports={"8081": "8081"},
            environment={
                "ORG_NAME": org_name,
                "DATA_BRIDGE_URL": "http://data-bridge:8090"
            },
            networks=["sim-network"],
            depends_on=["data-bridge"],
            healthcheck="/health"
        ))
        
        # WAF Proxy - Simulates Cloudflare WAF
        waf_config = self.config.get('controls', {}).get('waf', {})
        if waf_config.get('enabled', False):
            rate_limit = waf_config.get('rules', {}).get('rate_limiting', '100/min')
            # Extract number from "100/min" format
            rate_limit_num = int(rate_limit.split('/')[0]) if '/' in rate_limit else 100
            
            services.append(ServiceDefinition(
                name="security-waf",
                image="simulator-security-waf:latest",
                build_context="./simulator/services/security/waf",
                dockerfile="Dockerfile",
                ports={"8082": "8082"},
                environment={
                    "BACKEND_URL": "http://security-webapp:8081",
                    "RATE_LIMIT": str(rate_limit_num),
                    "BOT_DETECTION": str(waf_config.get('rules', {}).get('bot_detection', True)).lower()
                },
                networks=["sim-network"],
                depends_on=["security-webapp"],
                healthcheck="/health"
            ))
        
        return services
    
    def get_service_endpoints(self) -> Dict[str, str]:
        """Get URLs for deployed security services"""
        if not self.config.get('real_services', {}).get('enabled', False):
            return {}
        
        endpoints = {
            "data_bridge": "http://localhost:8090",
            "webapp": "http://localhost:8081"
        }
        
        # If WAF is enabled, it becomes the main entry point
        if self.config.get('controls', {}).get('waf', {}).get('enabled', False):
            endpoints["waf"] = "http://localhost:8082"
            endpoints["main"] = "http://localhost:8082"  # Main entry point
        else:
            endpoints["main"] = "http://localhost:8081"  # Direct to webapp
        
        return endpoints
    
    @classmethod
    def get_config_schema(cls) -> Optional[Type[BaseModel]]:
        """Pydantic schema for security module configuration"""
        
        class ControlConfig(BaseModel):
            enabled: bool = False
            provider: Optional[str] = None
            detection_rate: Optional[float] = None
            
            class Config:
                extra = "allow"
        
        class ScenarioConfig(BaseModel):
            enabled: bool = True
            
            class Config:
                extra = "allow"
        
        class RealServicesConfig(BaseModel):
            enabled: bool = False
            web_app: Dict[str, Any] = Field(default_factory=dict)
            waf: Dict[str, Any] = Field(default_factory=dict)
            
            class Config:
                extra = "allow"
        
        class SecurityModuleConfig(BaseModel):
            enabled: bool = True
            scenarios: Dict[str, ScenarioConfig] = Field(default_factory=dict)
            controls: Dict[str, ControlConfig] = Field(default_factory=dict)
            real_services: RealServicesConfig = Field(default_factory=RealServicesConfig)
            
            class Config:
                extra = "allow"  # Allow additional fields for flexibility
        
        return SecurityModuleConfig
    
    def can_retrofit(self, simulation_data: Dict[str, Any]) -> tuple[bool, str]:
        """Check if security module can be added to existing simulation"""
        # Use parent's check for required components
        can_add, reason = super().can_retrofit(simulation_data)
        if not can_add:
            return False, reason
        
        # Additional check: simulation should have users
        if not simulation_data.get('users'):
            return False, "Simulation must have users to add security module"
        
        return True, ""
    
    def retrofit(self, simulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add security module to existing simulation"""
        print(f"  [Security] Retrofitting security module to existing simulation")
        
        # Generate security data for existing users
        extended_data = self.extend_simulation_data(simulation_data)
        
        # Add tech stack extensions
        tech_extensions = self.get_tech_stack_extensions()
        if 'tech_stack' not in extended_data:
            extended_data['tech_stack'] = []
        extended_data['tech_stack'].extend(tech_extensions)
        
        print(f"  [Security] Added {len(tech_extensions)} tech stack components")
        print(f"  [Security] Generated security data for {len(extended_data.get('users', []))} users")
        
        return extended_data
    
    def get_status(self) -> Dict[str, Any]:
        """Get security module status"""
        status = super().get_status()
        
        # Load current security data
        security_data = self.simulation_data.get('security', {})
        
        status.update({
            'active_controls': len(security_data.get('controls', {})),
            'protected_users': len(security_data.get('users', [])),
            'total_attacks': len(security_data.get('attack_logs', [])),
            'scenarios_available': len(self.get_available_scenarios())
        })
        
        return status
