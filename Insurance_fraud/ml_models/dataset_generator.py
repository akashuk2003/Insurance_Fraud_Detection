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
    
    def __init__(self, n_samples=2000, fraud_ratio=0.18, noise_level=0.25):
        """
        Initialize dataset generator
        
        Args:
            n_samples: Total number of samples to generate
            fraud_ratio: Percentage of fraudulent claims (default: 18%)
            noise_level: Amount of noise/overlap between classes (0.0-0.5)
                        Higher = more realistic but lower model accuracy
        """
        self.n_samples = n_samples
        self.n_fraud = int(n_samples * fraud_ratio)
        self.n_legit = n_samples - self.n_fraud
        self.noise_level = noise_level
        
        # Feature ranges
        self.claim_types = ['AUTO', 'HEALTH', 'PROPERTY', 'LIFE']
        self.locations = ['Urban', 'Suburban', 'Rural']
        
    def generate_legitimate_claims(self):
        """Generate legitimate insurance claims"""
        data = []
        
        for _ in range(self.n_legit):
            claim_type = random.choice(self.claim_types)
            
            # Legitimate patterns (with noise for realistic ML accuracy)
            # Add noise: some legitimate claims look suspicious
            is_noisy = random.random() < self.noise_level
            
            if is_noisy:
                # Make some legitimate claims look like fraud
                claim_amount = np.random.normal(10000, 4000)  # Higher amounts
                policy_age_days = np.random.randint(30, 150)  # Newer policies
            else:
                claim_amount = np.random.normal(5000, 2000)  # Reasonable amounts
                policy_age_days = np.random.randint(90, 1800)  # Older policies
            
            claim_amount = max(500, min(25000, claim_amount))  # Cap at reasonable range
            claim_frequency = np.random.poisson(0.5)  # Few previous claims
            claim_frequency = min(claim_frequency, 3)
            
            # Time-based features (with noise - some legit claims happen at odd times)
            if is_noisy:
                incident_hour = random.choice([0, 1, 2, 3, 22, 23])  # Odd hours (looks suspicious)
                is_weekend = 1 if random.random() < 0.55 else 0  # More weekend claims
                is_round_amount = 1 if random.random() < 0.6 else 0  # More round amounts
                missing_documents = 1 if random.random() < 0.35 else 0  # More missing docs
                has_witnesses = 1 if random.random() < 0.35 else 0  # Less witnesses
                has_police_report = 1 if claim_type in ['AUTO', 'PROPERTY'] and random.random() < 0.35 else 0
            else:
                incident_hour = np.random.randint(6, 22)  # Normal hours
                is_weekend = 1 if random.random() < 0.25 else 0  # Normal weekend pattern
                is_round_amount = 1 if random.random() < 0.15 else 0  # Few round amounts
                missing_documents = 1 if random.random() < 0.05 else 0  # Rarely missing
                has_witnesses = 1 if random.random() < 0.7 else 0  # Usually has witnesses
                has_police_report = 1 if claim_type in ['AUTO', 'PROPERTY'] and random.random() < 0.6 else 0
            
            # Claim history
            days_since_last_claim = np.random.randint(180, 730) if claim_frequency > 0 else 999
            
            # Amount vs policy ratios
            policy_value = claim_amount * np.random.uniform(5, 20)
            claim_to_policy_ratio = claim_amount / policy_value
            
            # Customer age
            customer_age = np.random.randint(25, 70)
            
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
            
            # Fraudulent patterns (with noise for realistic ML accuracy)
            # Add noise: some fraudulent claims look legitimate
            is_noisy = random.random() < self.noise_level
            
            if is_noisy:
                # Make some fraud look like legitimate claims
                claim_amount = np.random.normal(6000, 2500)
                policy_age_days = np.random.randint(60, 400)
                claim_frequency = np.random.randint(0, 3)
                # Also make other features look legitimate
                incident_hour = np.random.randint(6, 22)  # Normal hours
                is_weekend = 1 if random.random() < 0.25 else 0  # Normal weekend pattern
                is_round_amount = 1 if random.random() < 0.15 else 0
                missing_documents = 1 if random.random() < 0.10 else 0  # Rarely missing
                has_witnesses = 1 if random.random() < 0.65 else 0  # More likely
                has_police_report = 1 if random.random() < 0.55 else 0  # More likely
            else:
                # Clear fraud patterns
                claim_amount = np.random.normal(12000, 5000)
                policy_age_days = np.random.randint(5, 120)
                claim_frequency = np.random.randint(2, 8)
                # Suspicious features
                incident_hour = random.choice([0, 1, 2, 3, 22, 23])  # Odd hours
                is_weekend = 1 if random.random() < 0.6 else 0  # More weekend claims
                is_round_amount = 1 if random.random() < 0.7 else 0  # Suspicious
                missing_documents = 1 if random.random() < 0.4 else 0  # Often missing
                has_witnesses = 1 if random.random() < 0.2 else 0  # Usually no witnesses
                has_police_report = 1 if random.random() < 0.3 else 0  # No police report
            
            claim_amount = max(3000, min(50000, claim_amount))
            
            # Round amount adjustment
            if is_round_amount:
                claim_amount = round(claim_amount / 1000) * 1000
            
            # Recent claims
            days_since_last_claim = np.random.randint(5, 60) if claim_frequency > 1 else 180
            
            # High claim to policy ratio
            policy_value = claim_amount * np.random.uniform(1.5, 4)
            claim_to_policy_ratio = claim_amount / policy_value
            
            # Customer age
            customer_age = np.random.randint(18, 65)
            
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
