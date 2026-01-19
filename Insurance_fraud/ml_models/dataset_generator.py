"""
Synthetic Insurance Fraud Dataset Generator

Generates realistic insurance claims data with both legitimate and fraudulent patterns
for training ML models.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os


class FraudDatasetGenerator:
    """Generate synthetic insurance fraud dataset"""
    
    def __init__(self, n_samples=2000, fraud_ratio=0.18):
        """
        Initialize dataset generator
        
        Args:
            n_samples: Total number of samples to generate
            fraud_ratio: Percentage of fraudulent claims (default: 18%)
        """
        self.n_samples = n_samples
        self.n_fraud = int(n_samples * fraud_ratio)
        self.n_legit = n_samples - self.n_fraud
        
        # Feature ranges
        self.claim_types = ['AUTO', 'HEALTH', 'PROPERTY', 'LIFE']
        self.locations = ['Urban', 'Suburban', 'Rural']
        
    def generate_legitimate_claims(self):
        """Generate legitimate insurance claims"""
        data = []
        
        for _ in range(self.n_legit):
            claim_type = random.choice(self.claim_types)
            
            # Legitimate patterns
            claim_amount = np.random.normal(5000, 2000)  # Reasonable amounts
            claim_amount = max(500, min(15000, claim_amount))  # Cap at reasonable range
            
            policy_age_days = np.random.randint(90, 1800)  # Older policies
            claim_frequency = np.random.poisson(0.5)  # Few previous claims
            claim_frequency = min(claim_frequency, 3)
            
            # Time-based features
            incident_hour = np.random.randint(6, 22)  # Normal hours
            is_weekend = 1 if random.random() < 0.25 else 0  # Less weekend claims
            
            # Amount patterns
            is_round_amount = 1 if claim_amount % 100 == 0 else 0
            is_round_amount = 1 if random.random() < 0.15 else 0  # Some round amounts
            
            # Document completeness
            missing_documents = 1 if random.random() < 0.05 else 0  # Rarely missing
            
            # Claim history
            days_since_last_claim = np.random.randint(180, 730) if claim_frequency > 0 else 999
            
            # Amount vs policy ratios
            policy_value = claim_amount * np.random.uniform(5, 20)
            claim_to_policy_ratio = claim_amount / policy_value
            
            # Customer age
            customer_age = np.random.randint(25, 70)
            
            # Witness availability
            has_witnesses = 1 if random.random() < 0.7 else 0
            
            # Police report (for relevant claims)
            has_police_report = 1 if claim_type in ['AUTO', 'PROPERTY'] and random.random() < 0.6 else 0
            
            # Injury severity (for relevant claims)
            injury_severity = np.random.randint(1, 5) if claim_type in ['AUTO', 'HEALTH'] else 0
            
            # Previous fraud flag
            previous_fraud_flag = 0
            
            data.append({
                'claim_type': claim_type,
                'claim_amount': round(claim_amount, 2),
                'policy_age_days': policy_age_days,
                'claim_frequency': claim_frequency,
                'incident_hour': incident_hour,
                'is_weekend': is_weekend,
                'is_round_amount': is_round_amount,
                'missing_documents': missing_documents,
                'days_since_last_claim': days_since_last_claim,
                'claim_to_policy_ratio': round(claim_to_policy_ratio, 3),
                'customer_age': customer_age,
                'has_witnesses': has_witnesses,
                'has_police_report': has_police_report,
                'injury_severity': injury_severity,
                'previous_fraud_flag': previous_fraud_flag,
                'is_fraud': 0
            })
        
        return data
    
    def generate_fraudulent_claims(self):
        """Generate fraudulent insurance claims with suspicious patterns"""
        data = []
        
        for _ in range(self.n_fraud):
            claim_type = random.choice(self.claim_types)
            
            # Fraudulent patterns
            # Higher amounts
            claim_amount = np.random.normal(12000, 5000)
            claim_amount = max(5000, min(50000, claim_amount))
            
            # Newer policies (fraud indicator)
            policy_age_days = np.random.randint(5, 120)
            
            # More frequent claims
            claim_frequency = np.random.randint(2, 8)
            
            # Suspicious timing
            incident_hour = random.choice([0, 1, 2, 3, 22, 23])  # Odd hours
            is_weekend = 1 if random.random() < 0.6 else 0  # More weekend claims
            
            # Round amounts (suspicious)
            is_round_amount = 1 if random.random() < 0.7 else 0
            if is_round_amount:
                claim_amount = round(claim_amount / 1000) * 1000
            
            # Missing documents
            missing_documents = 1 if random.random() < 0.4 else 0
            
            # Recent claims
            days_since_last_claim = np.random.randint(5, 60) if claim_frequency > 1 else 180
            
            # High claim to policy ratio
            policy_value = claim_amount * np.random.uniform(1.5, 4)
            claim_to_policy_ratio = claim_amount / policy_value
            
            # Customer age
            customer_age = np.random.randint(18, 65)
            
            # No witnesses (suspicious)
            has_witnesses = 1 if random.random() < 0.2 else 0
            
            # No police report
            has_police_report = 1 if random.random() < 0.3 else 0
            
            # Inconsistent injury
            injury_severity = np.random.randint(8, 11) if claim_type in ['AUTO', 'HEALTH'] else 0
            
            # Previous fraud flag
            previous_fraud_flag = 1 if random.random() < 0.3 else 0
            
            data.append({
                'claim_type': claim_type,
                'claim_amount': round(claim_amount, 2),
                'policy_age_days': policy_age_days,
                'claim_frequency': claim_frequency,
                'incident_hour': incident_hour,
                'is_weekend': is_weekend,
                'is_round_amount': is_round_amount,
                'missing_documents': missing_documents,
                'days_since_last_claim': days_since_last_claim,
                'claim_to_policy_ratio': round(claim_to_policy_ratio, 3),
                'customer_age': customer_age,
                'has_witnesses': has_witnesses,
                'has_police_report': has_police_report,
                'injury_severity': injury_severity,
                'previous_fraud_flag': previous_fraud_flag,
                'is_fraud': 1
            })
        
        return data
    
    def generate_dataset(self, output_path='ml_models/data/fraud_dataset.csv'):
        """Generate complete dataset and save to CSV"""
        legitimate_claims = self.generate_legitimate_claims()
        fraudulent_claims = self.generate_fraudulent_claims()
        
        # Combine and shuffle
        all_claims = legitimate_claims + fraudulent_claims
        random.shuffle(all_claims)
        
        # Create DataFrame
        df = pd.DataFrame(all_claims)
        
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save to CSV
        df.to_csv(output_path, index=False)
        
        print(f"Dataset generated successfully!")
        print(f"Total samples: {len(df)}")
        print(f"Fraudulent: {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.1f}%)")
        print(f"Legitimate: {(1-df['is_fraud']).sum()} ({(1-df['is_fraud']).mean()*100:.1f}%)")
        print(f"Saved to: {output_path}")
        
        return df


if __name__ == '__main__':
    generator = FraudDatasetGenerator(n_samples=2000, fraud_ratio=0.18)
    df = generator.generate_dataset()
    
    # Display sample statistics
    print("\n=== Dataset Statistics ===")
    print(df.describe())
    print("\n=== Feature Correlation with Fraud ===")
    correlations = df.corr()['is_fraud'].sort_values(ascending=False)
    print(correlations)
