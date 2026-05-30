"""
Account Takeover Scenario

Simulates various account takeover attack vectors and measures
effectiveness of security controls.
"""

import random
import json
from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime, timedelta


class AccountTakeoverScenario:
    """Account takeover attack simulation"""
    
    def __init__(self, simulation_path: Path, security_config: Dict[str, Any], params: Dict[str, Any]):
        """
        Initialize ATO scenario
        
        Args:
            simulation_path: Path to simulation directory
            security_config: Security module configuration
            params: Scenario parameters (intensity, duration, vectors)
        """
        self.simulation_path = simulation_path
        self.security_config = security_config
        self.params = params
        
        # Load simulation data
        with open(simulation_path / "simulation.json", 'r') as f:
            self.simulation_data = json.load(f)
        
        # Security data is stored in metadata.modules.data.security
        security_data = self.simulation_data.get('metadata', {}).get('modules', {}).get('data', {}).get('security', {})
        self.users = security_data.get('users', [])
        self.controls = security_data.get('controls', {})
        
        # Attack configuration
        self.intensity = params.get('intensity', 'medium')
        self.duration_minutes = params.get('duration_minutes', 60)
        self.enabled_vectors = params.get('vectors', ['phishing', 'credential_stuffing', 'brute_force'])
        
        # Results tracking
        self.results = {
            'scenario': 'account_takeover',
            'start_time': datetime.now().isoformat(),
            'intensity': self.intensity,
            'duration_minutes': self.duration_minutes,
            'attack_vectors_enabled': self.enabled_vectors,
            'attacks_attempted': 0,
            'attacks_successful': 0,
            'attacks_blocked': 0,
            'controls_triggered': {},
            'timeline': [],
            'user_impacts': {},
            'total_cost': 0,
            'roi_analysis': {}
        }
    
    def execute(self) -> Dict[str, Any]:
        """Execute the account takeover scenario"""
        
        print(f"\n🔒 Running Account Takeover Scenario")
        print(f"   Intensity: {self.intensity}")
        print(f"   Duration: {self.duration_minutes} minutes")
        print(f"   Attack Vectors: {', '.join(self.enabled_vectors)}")
        print(f"   Target Users: {len(self.users)}")
        print(f"   Active Controls: {len(self.controls)}\n")
        
        # Generate attack waves based on intensity
        attack_waves = self._generate_attack_waves()
        
        # Simulate each attack wave
        for wave_num, wave in enumerate(attack_waves, 1):
            print(f"Wave {wave_num}/{len(attack_waves)}: {wave['vector']} attack...")
            self._simulate_attack_wave(wave)
        
        # Calculate final metrics
        self._calculate_metrics()
        
        # Generate report
        self._generate_report()
        
        return self.results
    
    def _generate_attack_waves(self) -> List[Dict[str, Any]]:
        """Generate attack waves based on intensity and duration"""
        
        # Number of waves based on intensity
        waves_per_hour = {
            'low': 2,
            'medium': 5,
            'high': 10
        }
        
        num_waves = int(waves_per_hour[self.intensity] * (self.duration_minutes / 60))
        
        waves = []
        for i in range(num_waves):
            # Select attack vector based on weights
            vector = random.choice(self.enabled_vectors)
            
            # Determine number of attempts
            attempts_range = {
                'low': (5, 15),
                'medium': (15, 50),
                'high': (50, 200)
            }
            attempts = random.randint(*attempts_range[self.intensity])
            
            waves.append({
                'vector': vector,
                'attempts': attempts,
                'time_offset_minutes': (self.duration_minutes / num_waves) * i
            })
        
        return waves
    
    def _simulate_attack_wave(self, wave: Dict[str, Any]):
        """Simulate a single attack wave"""
        
        vector = wave['vector']
        attempts = wave['attempts']
        
        for _ in range(attempts):
            # Select random target user
            target = random.choice(self.users)
            
            # Simulate attack attempt
            attack_result = self._execute_attack(vector, target)
            
            # Evaluate controls
            blocked = self._evaluate_controls(vector, target, attack_result)
            
            # Record result
            self._record_attack(vector, target, attack_result, blocked)
    
    def _execute_attack(self, vector: str, target: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific attack vector"""
        
        if vector == 'phishing':
            return self._simulate_phishing(target)
        elif vector == 'credential_stuffing':
            return self._simulate_credential_stuffing(target)
        elif vector == 'brute_force':
            return self._simulate_brute_force(target)
        elif vector == 'session_hijacking':
            return self._simulate_session_hijacking(target)
        elif vector == 'social_engineering':
            return self._simulate_social_engineering(target)
        else:
            return {'success': False, 'reason': 'unknown_vector'}
    
    def _simulate_phishing(self, target: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate phishing attack"""
        
        # Base success rate
        base_success_rate = 0.30  # 30% base phishing success rate
        
        # Adjust based on user factors
        if target.get('security_training', {}).get('completed'):
            base_success_rate *= 0.4  # Training reduces success by 60%
        
        if target.get('mfa_enabled'):
            base_success_rate *= 0.1  # MFA makes phishing much harder
        
        if target.get('credentials', {}).get('compromised'):
            base_success_rate *= 1.5  # Already compromised users more vulnerable
        
        success = random.random() < base_success_rate
        
        return {
            'success': success,
            'vector': 'phishing',
            'method': random.choice(['email', 'sms', 'voice']),
            'credential_captured': success,
            'base_success_rate': 0.30,
            'adjusted_success_rate': base_success_rate
        }
    
    def _simulate_credential_stuffing(self, target: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate credential stuffing attack"""
        
        # Success depends on password reuse
        success = target.get('credentials', {}).get('reused_password', False) and random.random() < 0.002
        
        return {
            'success': success,
            'vector': 'credential_stuffing',
            'credential_source': 'leaked_database',
            'attempts': random.randint(1, 10)
        }
    
    def _simulate_brute_force(self, target: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate brute force attack"""
        
        # Success depends on password strength
        password_strength = target.get('credentials', {}).get('password_strength', 'medium')
        success_rates = {'weak': 0.15, 'medium': 0.02, 'strong': 0.001}
        
        success = random.random() < success_rates.get(password_strength, 0.02)
        
        return {
            'success': success,
            'vector': 'brute_force',
            'attempts': random.randint(100, 10000),
            'password_strength': password_strength
        }
    
    def _simulate_session_hijacking(self, target: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate session hijacking"""
        
        success = random.random() < 0.05  # 5% success rate
        
        return {
            'success': success,
            'vector': 'session_hijacking',
            'method': random.choice(['xss', 'csrf', 'session_fixation'])
        }
    
    def _simulate_social_engineering(self, target: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate social engineering attack"""
        
        base_success_rate = 0.20
        
        if target.get('security_training', {}).get('completed'):
            base_success_rate *= 0.3
        
        success = random.random() < base_success_rate
        
        return {
            'success': success,
            'vector': 'social_engineering',
            'method': random.choice(['pretexting', 'baiting', 'quid_pro_quo'])
        }
    
    def _evaluate_controls(self, vector: str, target: Dict[str, Any], attack_result: Dict[str, Any]) -> bool:
        """Evaluate if security controls block the attack"""
        
        if not attack_result.get('success'):
            return False  # Attack already failed
        
        blocked = False
        
        # Identity validation
        if 'identity_validation' in self.controls and self.controls['identity_validation']['enabled']:
            detection_rate = self.controls['identity_validation']['detection_rate']
            if random.random() < detection_rate:
                blocked = True
                self._record_control_trigger('identity_validation', vector)
        
        # WAF
        if 'waf' in self.controls and self.controls['waf']['enabled']:
            # WAF is effective against brute force and credential stuffing
            if vector in ['brute_force', 'credential_stuffing']:
                if random.random() < 0.85:  # 85% detection for these vectors
                    blocked = True
                    self._record_control_trigger('waf', vector)
        
        # MFA
        if target.get('mfa_enabled') and vector != 'session_hijacking':
            # MFA blocks most attacks except session hijacking
            if random.random() < 0.95:  # 95% effectiveness
                blocked = True
                self._record_control_trigger('mfa', vector)
        
        return blocked
    
    def _record_control_trigger(self, control: str, vector: str):
        """Record a control trigger event"""
        if control not in self.results['controls_triggered']:
            self.results['controls_triggered'][control] = {}
        if vector not in self.results['controls_triggered'][control]:
            self.results['controls_triggered'][control][vector] = 0
        self.results['controls_triggered'][control][vector] += 1
    
    def _record_attack(self, vector: str, target: Dict[str, Any], attack_result: Dict[str, Any], blocked: bool):
        """Record an attack attempt"""
        self.results['attacks_attempted'] += 1
        
        if attack_result.get('success') and not blocked:
            self.results['attacks_successful'] += 1
            
            # Track user impact
            user_id = target['id']
            if user_id not in self.results['user_impacts']:
                self.results['user_impacts'][user_id] = {
                    'name': target['name'],
                    'attacks_received': 0,
                    'attacks_successful': 0
                }
            self.results['user_impacts'][user_id]['attacks_received'] += 1
            self.results['user_impacts'][user_id]['attacks_successful'] += 1
        
        if blocked:
            self.results['attacks_blocked'] += 1
        
        # Add to timeline (sample 10% for readability)
        if random.random() < 0.1:
            self.results['timeline'].append({
                'vector': vector,
                'target': target['name'],
                'success': attack_result.get('success') and not blocked,
                'blocked': blocked
            })
    
    def _calculate_metrics(self):
        """Calculate final metrics"""
        total = self.results['attacks_attempted']
        
        if total > 0:
            self.results['success_rate'] = round((self.results['attacks_successful'] / total) * 100, 2)
            self.results['block_rate'] = round((self.results['attacks_blocked'] / total) * 100, 2)
        else:
            self.results['success_rate'] = 0
            self.results['block_rate'] = 0
        
        # Calculate control costs
        monthly_cost = 0
        for control_name, control in self.controls.items():
            if 'cost_per_user_per_month' in control:
                monthly_cost += control['cost_per_user_per_month'] * len(self.users)
            elif 'cost_per_month' in control:
                monthly_cost += control['cost_per_month']
        
        self.results['total_cost'] = round(monthly_cost, 2)
        
        # ROI analysis
        # Assume each successful ATO costs $10,000 on average
        cost_per_ato = 10000
        prevented_attacks = self.results['attacks_blocked']
        value_protected = prevented_attacks * cost_per_ato
        
        if monthly_cost > 0:
            roi_months = (monthly_cost / (value_protected / (self.duration_minutes / 60 / 24 / 30))) if value_protected > 0 else float('inf')
            self.results['roi_analysis'] = {
                'monthly_control_cost': monthly_cost,
                'prevented_attacks': prevented_attacks,
                'estimated_value_protected': value_protected,
                'roi_months': round(roi_months, 1) if roi_months != float('inf') else 'N/A'
            }
    
    def _generate_report(self):
        """Generate human-readable report"""
        print(f"\n" + "="*60)
        print(f"ACCOUNT TAKEOVER SIMULATION RESULTS")
        print(f"="*60)
        print(f"\n📊 Attack Statistics:")
        print(f"   Total Attempts: {self.results['attacks_attempted']}")
        print(f"   Successful: {self.results['attacks_successful']} ({self.results['success_rate']}%)")
        print(f"   Blocked: {self.results['attacks_blocked']} ({self.results['block_rate']}%)")
        
        if self.results['controls_triggered']:
            print(f"\n🛡️  Control Effectiveness:")
            for control, vectors in self.results['controls_triggered'].items():
                total_blocks = sum(vectors.values())
                print(f"   {control}: {total_blocks} blocks")
                for vector, count in vectors.items():
                    print(f"      - {vector}: {count}")
        
        if self.results['roi_analysis']:
            roi = self.results['roi_analysis']
            print(f"\n💰 ROI Analysis:")
            print(f"   Monthly Control Cost: ${roi['monthly_control_cost']:.2f}")
            print(f"   Attacks Prevented: {roi['prevented_attacks']}")
            print(f"   Value Protected: ${roi['estimated_value_protected']:,.2f}")
            print(f"   Break-even: {roi['roi_months']} months")
        
        print(f"\n" + "="*60 + "\n")
        
        self.results['end_time'] = datetime.now().isoformat()
