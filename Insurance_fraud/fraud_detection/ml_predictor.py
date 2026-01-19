"""
ML-Based Fraud Prediction (Stage 2)

Loads trained ML models and makes fraud predictions with explainability.
"""

import joblib
import numpy as np
import os
from analytics.models import MLModel


class MLPredictor:
    """ML-based fraud prediction with model comparison"""
    
    def __init__(self):
        """Initialize predictor and load models"""
        self.models = {}
        self.scaler = None
        self.label_encoders = {}
        self.feature_names = []
        self.load_models()
    
    def load_models(self):
        """Load all trained models from disk"""
        model_dir = 'ml_models/saved_models'
        
        if not os.path.exists(model_dir):
            print(f"Warning: Model directory {model_dir} not found. Train models first.")
            return
        
        try:
            # Load scaler
            scaler_path = os.path.join(model_dir, 'scaler.pkl')
            if os.path.exists(scaler_path):
                self.scaler = joblib.load(scaler_path)
            
            # Load label encoders
            le_path = os.path.join(model_dir, 'label_encoders.pkl')
            if os.path.exists(le_path):
                self.label_encoders = joblib.load(le_path)
            
            # Load feature names
            features_path = os.path.join(model_dir, 'feature_names.pkl')
            if os.path.exists(features_path):
                self.feature_names = joblib.load(features_path)
            
            # Load individual models
            model_files = {
                'logistic_regression': 'logistic_regression.pkl',
                'random_forest': 'random_forest.pkl',
                'xgboost': 'xgboost.pkl'
            }
            
            for name, filename in model_files.items():
                path = os.path.join(model_dir, filename)
                if os.path.exists(path):
                    self.models[name] = joblib.load(path)
                    print(f"Loaded {name}")
            
        except Exception as e:
            print(f"Error loading models: {e}")
    
    def extract_features(self, claim):
        """Extract features from a claim for prediction"""
        # Encode claim type
        claim_type_encoded = 0
        if 'claim_type' in self.label_encoders:
            try:
                claim_type_encoded = self.label_encoders['claim_type'].transform([claim.claim_type])[0]
            except:
                claim_type_encoded = 0
        
        # Count recent claims
        from claims.models import Claim
        from django.utils import timezone
        from datetime import timedelta
        
        claim_frequency = Claim.objects.filter(
            customer=claim.customer,
            submission_date__lt=claim.submission_date
        ).count()
        
        # Calculate days since last claim
        last_claim = Claim.objects.filter(
            customer=claim.customer,
            submission_date__lt=claim.submission_date
        ).order_by('-submission_date').first()
        
        days_since_last_claim = 999
        if last_claim:
            delta = claim.submission_date - last_claim.submission_date
            days_since_last_claim = delta.days
        
        # Incident hour (default to 12 noon if not available)
        incident_hour = 12
        
        # Weekend flag
        is_weekend = 1 if claim.incident_date.weekday() >= 5 else 0
        
        # Round amount check
        is_round_amount = 1 if float(claim.claim_amount) % 1000 == 0 else 0
        
        # Missing documents
        missing_documents = 1 if claim.documents.count() < 2 else 0
        
        # Estimate claim to policy ratio (simplified)
        claim_to_policy_ratio = 0.3  # Default assumption
        
        # Customer age (default if not available)
        customer_age = 40
        
        # Witnesses and police report
        has_witnesses = 0  # Default
        has_police_report = 1 if claim.documents.filter(document_type='POLICE_REPORT').exists() else 0
        
        # Injury severity (default)
        injury_severity = 0
        
        # Previous fraud flag (simplified)
        previous_fraud_flag = 0
        
        # Create feature vector
        features = {
            'claim_type_encoded': claim_type_encoded,
            'claim_amount': float(claim.claim_amount),
            'policy_age_days': claim.policy_age_days,
            'claim_frequency': claim_frequency,
            'incident_hour': incident_hour,
            'is_weekend': is_weekend,
            'is_round_amount': is_round_amount,
            'missing_documents': missing_documents,
            'days_since_last_claim': days_since_last_claim,
            'claim_to_policy_ratio': claim_to_policy_ratio,
            'customer_age': customer_age,
            'has_witnesses': has_witnesses,
            'has_police_report': has_police_report,
            'injury_severity': injury_severity,
            'previous_fraud_flag': previous_fraud_flag,
        }
        
        # Order features according to training
        feature_vector = [features[fname] for fname in self.feature_names]
        
        return np.array(feature_vector).reshape(1, -1), features
    
    def predict_fraud(self, claim):
        """Predict fraud probability using all loaded models"""
        if not self.models:
            return {
                'ml_probability': 0.0,
                'predictions': {},
                'error': 'Models not loaded. Train models first using: python manage.py train_ml'
            }
        
        try:
            # Extract features
            X, feature_dict = self.extract_features(claim)
            
            # Scale features
            X_scaled = X
            if self.scaler:
                X_scaled = self.scaler.transform(X)
            
            predictions = {}
            
            # Get predictions from each model
            for name, model in self.models.items():
                if model is not None:
                    # Use scaled features for logistic regression, original for tree-based
                    features_to_use = X_scaled if name == 'logistic_regression' else X
                    
                    proba = model.predict_proba(features_to_use)[0][1]
                    prediction = model.predict(features_to_use)[0]
                    
                    predictions[name] = {
                        'probability': float(proba),
                        'prediction': int(prediction),
                        'label': 'Fraudulent' if prediction == 1 else 'Legitimate'
                    }
            
            # Calculate average probability
            if predictions:
                avg_probability = np.mean([p['probability'] for p in predictions.values()])
            else:
                avg_probability = 0.0
            
            return {
                'ml_probability': avg_probability,
                'predictions': predictions,
                'feature_importance': self.get_feature_importance(feature_dict)
            }
        
        except Exception as e:
            return {
                'ml_probability': 0.0,
                'predictions': {},
                'error': f'Prediction error: {str(e)}'
            }
    
    def get_feature_importance(self, features):
        """Get feature importance for explainability"""
        # Use Random Forest feature importance if available
        if 'random_forest' not in self.models:
            return {}
        
        rf_model = self.models['random_forest']
        if not hasattr(rf_model, 'feature_importances_'):
            return {}
        
        importances = rf_model.feature_importances_
        feature_importance = {}
        
        for i, fname in enumerate(self.feature_names):
            if i < len(importances):
                feature_importance[fname] = {
                    'value': features.get(fname, 0),
                    'importance': float(importances[i])
                }
        
        # Sort by importance
        sorted_features = sorted(
            feature_importance.items(),
            key=lambda x: x[1]['importance'],
            reverse=True
        )
        
        return dict(sorted_features[:10])  # Top 10 features
