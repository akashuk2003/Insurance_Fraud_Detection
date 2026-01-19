"""
ML Model Training Pipeline

Trains multiple ML models for fraud detection and saves them for use in production.
"""

import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score
)
import warnings
warnings.filterwarnings('ignore')

# Optional: XGBoost (install if available)
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("XGBoost not available. Skipping XGBoost model.")


class FraudModelTrainer:
    """Train and evaluate fraud detection models"""
    
    def __init__(self, data_path='ml_models/data/fraud_dataset.csv'):
        """Initialize trainer with dataset"""
        self.data_path = data_path
        self.models = {}
        self.scalers = {}
        self.label_encoders = {}
        self.feature_names = []
        self.results = {}
        
    def load_and_preprocess_data(self):
        """Load dataset and prepare features"""
        print("Loading dataset...")
        df = pd.read_csv(self.data_path)
        
        # Encode categorical features
        le_claim_type = LabelEncoder()
        df['claim_type_encoded'] = le_claim_type.fit_transform(df['claim_type'])
        self.label_encoders['claim_type'] = le_claim_type
        
        # Select features
        feature_cols = [
            'claim_type_encoded', 'claim_amount', 'policy_age_days',
            'claim_frequency', 'incident_hour', 'is_weekend', 'is_round_amount',
            'missing_documents', 'days_since_last_claim', 'claim_to_policy_ratio',
            'customer_age', 'has_witnesses', 'has_police_report', 'injury_severity',
            'previous_fraud_flag'
        ]
        
        X = df[feature_cols]
        y = df['is_fraud']
        
        self.feature_names = feature_cols
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        self.scalers['standard'] = scaler
        
        print(f"Training samples: {len(X_train)}")
        print(f"Testing samples: {len(X_test)}")
        print(f"Fraud rate: {y.mean()*100:.2f}%")
        
        return X_train_scaled, X_test_scaled, y_train, y_test, X_train, X_test
    
    def train_logistic_regression(self, X_train, y_train):
        """Train Logistic Regression model"""
        print("\n=== Training Logistic Regression ===")
        
        lr_model = LogisticRegression(
            random_state=42,
            max_iter=1000,
            class_weight='balanced'
        )
        
        lr_model.fit(X_train, y_train)
        self.models['logistic_regression'] = lr_model
        
        # Cross-validation
        cv_scores = cross_val_score(lr_model, X_train, y_train, cv=5, scoring='f1')
        print(f"Cross-validation F1 scores: {cv_scores}")
        print(f"Mean CV F1: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        return lr_model
    
    def train_random_forest(self, X_train, y_train):
        """Train Random Forest model"""
        print("\n=== Training Random Forest ===")
        
        rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=10,
            min_samples_leaf=5,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1
        )
        
        rf_model.fit(X_train, y_train)
        self.models['random_forest'] = rf_model
        
        # Cross-validation
        cv_scores = cross_val_score(rf_model, X_train, y_train, cv=5, scoring='f1')
        print(f"Cross-validation F1 scores: {cv_scores}")
        print(f"Mean CV F1: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        return rf_model
    
    def train_xgboost(self, X_train, y_train):
        """Train XGBoost model (if available)"""
        if not XGBOOST_AVAILABLE:
            print("\n=== Skipping XGBoost (not installed) ===")
            return None
        
        print("\n=== Training XGBoost ===")
        
        # Calculate scale_pos_weight for imbalanced data
        scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
        
        xgb_model = XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            scale_pos_weight=scale_pos_weight,
            random_state=42,
            eval_metric='logloss'
        )
        
        xgb_model.fit(X_train, y_train)
        self.models['xgboost'] = xgb_model
        
        # Evaluate directly instead of cross_val_score to avoid sklearn compatibility issues
        y_pred = xgb_model.predict(X_train)
        from sklearn.metrics import f1_score as f1
        train_f1 = f1(y_train, y_pred)
        print(f"Training F1 Score: {train_f1:.4f}")
        
        return xgb_model
    
    def evaluate_model(self, model, X_test, y_test, model_name):
        """Evaluate model performance"""
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)[:, 1]
        
        metrics = {
            'model_name': model_name,
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1_score': f1_score(y_test, y_pred),
            'roc_auc': roc_auc_score(y_test, y_proba)
        }
        
        print(f"\n=== {model_name} Evaluation ===")
        print(f"Accuracy:  {metrics['accuracy']:.4f}")
        print(f"Precision: {metrics['precision']:.4f}")
        print(f"Recall:    {metrics['recall']:.4f}")
        print(f"F1 Score:  {metrics['f1_score']:.4f}")
        print(f"ROC AUC:   {metrics['roc_auc']:.4f}")
        
        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test, y_pred))
        
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        self.results[model_name] = metrics
        
        return metrics
    
    def get_feature_importance(self, model, model_name):
        """Extract feature importance"""
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importances = np.abs(model.coef_[0])
        else:
            return None
        
        feature_importance = dict(zip(self.feature_names, importances))
        sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
        
        print(f"\n=== {model_name} Feature Importance ===")
        for feature, importance in sorted_features[:10]:
            print(f"{feature}: {importance:.4f}")
        
        return feature_importance
    
    def save_models(self, output_dir='ml_models/saved_models'):
        """Save trained models and scalers"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save models
        for name, model in self.models.items():
            if model is not None:
                model_path = os.path.join(output_dir, f'{name}.pkl')
                joblib.dump(model, model_path)
                print(f"Saved {name} to {model_path}")
        
        # Save scaler
        scaler_path = os.path.join(output_dir, 'scaler.pkl')
        joblib.dump(self.scalers['standard'], scaler_path)
        print(f"Saved scaler to {scaler_path}")
        
        # Save label encoders
        le_path = os.path.join(output_dir, 'label_encoders.pkl')
        joblib.dump(self.label_encoders, le_path)
        print(f"Saved label encoders to {le_path}")
        
        # Save feature names
        features_path = os.path.join(output_dir, 'feature_names.pkl')
        joblib.dump(self.feature_names, features_path)
        print(f"Saved feature names to {features_path}")
        
        # Save results
        results_df = pd.DataFrame(self.results).T
        results_path = os.path.join(output_dir, 'model_comparison.csv')
        results_df.to_csv(results_path)
        print(f"Saved results to {results_path}")
    
    def train_all_models(self):
        """Complete training pipeline"""
        # Load data
        X_train_scaled, X_test_scaled, y_train, y_test, X_train, X_test = self.load_and_preprocess_data()
        
        # Train models
        lr_model = self.train_logistic_regression(X_train_scaled, y_train)
        rf_model = self.train_random_forest(X_train, y_train)  # RF doesn't need scaling
        xgb_model = self.train_xgboost(X_train, y_train) if XGBOOST_AVAILABLE else None
        
        # Evaluate models
        self.evaluate_model(lr_model, X_test_scaled, y_test, 'Logistic Regression')
        self.evaluate_model(rf_model, X_test, y_test, 'Random Forest')
        if xgb_model is not None:
            self.evaluate_model(xgb_model, X_test, y_test, 'XGBoost')
        
        # Feature importance
        self.get_feature_importance(lr_model, 'Logistic Regression')
        self.get_feature_importance(rf_model, 'Random Forest')
        if xgb_model is not None:
            self.get_feature_importance(xgb_model, 'XGBoost')
        
        # Save models
        self.save_models()
        
        print("\n=== Training Complete ===")
        print("Model comparison:")
        print(pd.DataFrame(self.results).T)


if __name__ == '__main__':
    trainer = FraudModelTrainer()
    trainer.train_all_models()
