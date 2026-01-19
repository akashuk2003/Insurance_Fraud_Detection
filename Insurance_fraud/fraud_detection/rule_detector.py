"""
Rule-Based Fraud Detection (Stage 1)

Implements configurable fraud rules to detect suspicious patterns in claims.
"""

from fraud_detection.models import FraudRule
from datetime import timedelta
from django.utils import timezone


class RuleBasedDetector:
    """Rule-based fraud detection engine"""
    
    def __init__(self):
        """Initialize detector with active rules from database"""
        self.active_rules = FraudRule.objects.filter(is_active=True)
    
    def check_high_claim_amount(self, claim):
        """Check if claim amount is unusually high"""
        # Define thresholds by claim type
        thresholds = {
            'AUTO': 20000,
            'HEALTH': 30000,
            'PROPERTY': 50000,
            'LIFE': 100000,
        }
        
        threshold = thresholds.get(claim.claim_type, 15000)
        
        if claim.claim_amount > threshold:
            return {
                'rule': 'high_claim_amount',
                'triggered': True,
                'severity': 7,
                'description': f'Claim amount ${claim.claim_amount:,.2f} exceeds normal threshold ${threshold:,.2f}'
            }
        return None
    
    def check_new_policy(self, claim):
        """Check if claim is filed soon after policy start"""
        policy_age = claim.policy_age_days
        
        if policy_age < 30:
            severity = 9 if policy_age < 7 else 7
            return {
                'rule': 'new_policy',
                'triggered': True,
                'severity': severity,
                'description': f'Policy only {policy_age} days old when claim filed (Suspicious timing)'
            }
        return None
    
    def check_multiple_recent_claims(self, claim):
        """Check for multiple claims in short period"""
        from claims.models import Claim
        
        # Check claims in last 60 days
        recent_claims = Claim.objects.filter(
            customer=claim.customer,
            submission_date__gte=timezone.now() - timedelta(days=60)
        ).exclude(id=claim.id).count()
        
        if recent_claims >= 2:
            return {
                'rule': 'multiple_recent_claims',
                'triggered': True,
                'severity': 8,
                'description': f'{recent_claims} other claims filed in last 60 days (Possible fraud pattern)'
            }
        return None
    
    def check_round_amount(self, claim):
        """Check if claim amount is a suspicious round number"""
        amount = float(claim.claim_amount)
        
        # Check if divisible by 1000
        if amount >= 5000 and amount % 1000 == 0:
            return {
                'rule': 'round_amount',
                'triggered': True,
                'severity': 4,
                'description': f'Claim amount is exact round number: ${amount:,.2f} (May indicate estimation)'
            }
        return None
    
    def check_missing_documents(self, claim):
        """Check if required documents are missing"""
        required_docs_by_type = {
            'AUTO': 2,  # Police report, repair invoice
            'HEALTH': 2,  # Medical report, bills
            'PROPERTY': 2,  # Damage photos, repair estimate
            'LIFE': 1,  # Death certificate
        }
        
        min_docs = required_docs_by_type.get(claim.claim_type, 1)
        actual_docs = claim.documents.count()
        
        if actual_docs < min_docs:
            return {
                'rule': 'missing_documents',
                'triggered': True,
                'severity': 6,
                'description': f'Only {actual_docs} documents uploaded (Expected at least {min_docs})'
            }
        return None
    
    def check_claim_frequency(self, claim):
        """Check customer's historical claim frequency"""
        from claims.models import Claim
        
        # Count all claims by customer
        total_claims = Claim.objects.filter(customer=claim.customer).count()
        
        if total_claims >= 5:
            return {
                'rule': 'high_claim_frequency',
                'triggered': True,
                'severity': 7,
                'description': f'Customer has filed {total_claims} total claims (High claim frequency)'
            }
        return None
    
    def check_weekend_claim(self, claim):
        """Check if incident occurred on weekend"""
        if claim.incident_date.weekday() >= 5:  # Saturday or Sunday
            return {
                'rule': 'weekend_incident',
                'triggered': True,
                'severity': 3,
                'description': 'Incident occurred on weekend (Slightly elevated risk)'
            }
        return None
    
    def check_claim_to_policy_ratio(self, claim):
        """Check if claim amount is high relative to policy age"""
        # Estimate: newer policy, higher ratio is suspicious
        if claim.policy_age_days < 180 and claim.claim_amount > 10000:
            return {
                'rule': 'high_claim_policy_ratio',
                'triggered': True,
                'severity': 6,
                'description': f'High claim amount ${claim.claim_amount:,.2f} on relatively new policy ({claim.policy_age_days} days)'
            }
        return None
    
    def analyze_claim(self, claim):
        """Run all fraud rules on a claim"""
        triggered_rules = []
        
        # Run all rule checks
        checks = [
            self.check_high_claim_amount(claim),
            self.check_new_policy(claim),
            self.check_multiple_recent_claims(claim),
            self.check_round_amount(claim),
            self.check_missing_documents(claim),
            self.check_claim_frequency(claim),
            self.check_weekend_claim(claim),
            self.check_claim_to_policy_ratio(claim),
        ]
        
        # Collect triggered rules
        for result in checks:
            if result and result.get('triggered'):
                triggered_rules.append(result)
        
        # Calculate rule-based score (0-100)
        if not triggered_rules:
            rule_score = 0
        else:
            # Weighted average of severity scores
            total_severity = sum(rule['severity'] for rule in triggered_rules)
            avg_severity = total_severity / len(triggered_rules)
            rule_score = min(100, avg_severity * 10)
        
        return {
            'rule_based_score': rule_score,
            'triggered_rules': triggered_rules,
            'total_flags': len(triggered_rules)
        }
