"""
Fraud Detection Orchestrator

Coordinates all 5 fraud detection stages and generates final risk assessment.
"""

from fraud_detection.rule_detector import RuleBasedDetector
from fraud_detection.ml_predictor import MLPredictor
from fraud_detection.image_analyzer import ImageAnalyzer
from fraud_detection.document_verifier import DocumentVerifier
from fraud_detection.models import FraudScore


class FraudDetectionOrchestrator:
    """Orchestrates complete fraud detection pipeline"""
    
    def __init__(self):
        """Initialize all detection stages"""
        self.rule_detector = RuleBasedDetector()
        self.ml_predictor = MLPredictor()
        self.image_analyzer = ImageAnalyzer()
        self.document_verifier = DocumentVerifier()
    
    def run_full_analysis(self, claim):
        """
        Run complete 5-stage fraud detection pipeline
        
        Stages:
        1. Rule-Based Detection
        2. ML Prediction
        3. Risk Scoring (combined)
        4. Image Analysis
        5. Document Verification
        """
        print(f"Running fraud analysis for claim {claim.claim_id}...")
        
        # Stage 1: Rule-Based Detection
        print("  Stage 1: Rule-Based Detection...")
        rule_result = self.rule_detector.analyze_claim(claim)
        
        # Stage 2: ML Prediction
        print("  Stage 2: ML Prediction...")
        ml_result = self.ml_predictor.predict_fraud(claim)
        
        # Stage 4: Image Analysis
        print("  Stage 4: Image Analysis...")
        image_result = self.image_analyzer.analyze_claim_images(claim)
        
        # Stage 5: Document Verification
        print("  Stage 5: Document Verification...")
        doc_result = self.document_verifier.analyze_claim_documents(claim)
        
        # Stage 3: Calculate Final Risk Score (weighted combination)
        print("  Stage 3: Calculating Final Risk Score...")
        final_risk_score = self.calculate_final_risk_score(
            rule_result, ml_result, image_result, doc_result
        )
        
        # Generate explainable fraud summary
        fraud_reasons = self.generate_fraud_explanation(
            rule_result, ml_result, image_result, doc_result
        )
        
        # Save or update FraudScore
        fraud_score, created = FraudScore.objects.update_or_create(
            claim=claim,
            defaults={
                'rule_based_score': rule_result['rule_based_score'],
                'ml_probability': ml_result['ml_probability'],
                'image_risk_score': image_result['image_risk_score'],
                'document_risk_score': doc_result['document_risk_score'],
                'final_risk_score': final_risk_score,
                'fraud_reasons': fraud_reasons,
                'feature_importance': ml_result.get('feature_importance', {})
            }
        )
        
        # Calculate and set risk level
        fraud_score.calculate_risk_level()
        fraud_score.save()
        
        # Update claim status based on risk
        self.update_claim_status(claim, fraud_score)
        
        print(f"  Analysis complete! Risk Level: {fraud_score.risk_level}")
        
        return fraud_score
    
    def calculate_final_risk_score(self, rule_result, ml_result, image_result, doc_result):
        """
        Calculate weighted final risk score
        
        Weights (ML-prioritized for demonstration):
        - Rule-based: 15%
        - ML probability: 45% (PRIMARY)
        - Image risk: 20%
        - Document risk: 20%
        """
        rule_score = rule_result['rule_based_score']
        ml_score = ml_result['ml_probability'] * 100  # Convert to 0-100
        image_score = image_result['image_risk_score']
        doc_score = doc_result['document_risk_score']
        
        # Weighted average with ML as primary contributor
        final_score = (
            rule_score * 0.15 +
            ml_score * 0.45 +
            image_score * 0.20 +
            doc_score * 0.20
        )
        
        return min(100, final_score)
    
    def generate_fraud_explanation(self, rule_result, ml_result, image_result, doc_result):
        """Generate human-readable fraud explanation with enhanced ML insights"""
        reasons = []
        
        # Add rule-based flags
        for rule in rule_result.get('triggered_rules', []):
            reasons.append({
                'source': 'Rule-Based',
                'severity': rule['severity'],
                'description': rule['description']
            })
        
        # Add detailed ML prediction insights
        ml_prob = ml_result['ml_probability']
        predictions = ml_result.get('predictions', {})
        
        if ml_prob > 0.7:
            reasons.append({
                'source': 'ML Model',
                'severity': 9,
                'description': f'⚠️ HIGH ALERT: ML ensemble predicts {ml_prob*100:.1f}% fraud probability'
            })
        elif ml_prob > 0.4:
            reasons.append({
                'source': 'ML Model',
                'severity': 6,
                'description': f'ML models predict {ml_prob*100:.1f}% fraud probability (Moderate risk)'
            })
        elif ml_prob > 0.2:
            reasons.append({
                'source': 'ML Model',
                'severity': 3,
                'description': f'ML models predict {ml_prob*100:.1f}% fraud probability (Low risk)'
            })
        
        # Add individual model predictions
        for model_name, pred in predictions.items():
            model_display = model_name.replace('_', ' ').title()
            if pred['probability'] > 0.5:
                reasons.append({
                    'source': f'ML - {model_display}',
                    'severity': 7,
                    'description': f'{model_display}: {pred["probability"]*100:.1f}% confidence → {pred["label"]}'
                })
        
        # Add feature importance insights
        feature_importance = ml_result.get('feature_importance', {})
        if feature_importance:
            top_features = list(feature_importance.items())[:3]
            for fname, fdata in top_features:
                if fdata['importance'] > 0.1:
                    readable_name = fname.replace('_', ' ').title()
                    reasons.append({
                        'source': 'ML Feature',
                        'severity': 4,
                        'description': f'Key factor: {readable_name} (importance: {fdata["importance"]*100:.1f}%)'
                    })
        
        # Add image analysis flags
        for flag in image_result.get('flags', []):
            reasons.append({
                'source': 'Image Analysis',
                'severity': 6,
                'description': flag
            })
        
        # Add document verification flags
        for flag in doc_result.get('flags', []):
            reasons.append({
                'source': 'Document Verification',
                'severity': 6,
                'description': flag
            })
        
        # Sort by severity
        reasons.sort(key=lambda x: x['severity'], reverse=True)
        
        return reasons
    
    def update_claim_status(self, claim, fraud_score):
        """Update claim status based on fraud risk level"""
        if fraud_score.risk_level == 'HIGH':
            claim.status = 'UNDER_INVESTIGATION'
            claim.save()
            
            # Create investigation if it doesn't exist
            from investigations.models import Investigation
            Investigation.objects.get_or_create(
                claim=claim,
                defaults={'priority': 'HIGH'}
            )
        
        elif fraud_score.risk_level == 'MEDIUM':
            if claim.status == 'SUBMITTED':
                claim.status = 'PENDING_REVIEW'
                claim.save()
                
                # Create investigation for MEDIUM risk too
                from investigations.models import Investigation
                Investigation.objects.get_or_create(
                    claim=claim,
                    defaults={'priority': 'MEDIUM'}
                )
    
    def get_model_comparison(self, claim):
        """Get detailed model comparison for a claim"""
        ml_result = self.ml_predictor.predict_fraud(claim)
        
        if 'predictions' not in ml_result:
            return None
        
        comparison = []
        for model_name, pred in ml_result['predictions'].items():
            comparison.append({
                'model': model_name.replace('_', ' ').title(),
                'probability': pred['probability'],
                'prediction': pred['label'],
                'confidence': 'High' if abs(pred['probability'] - 0.5) > 0.3 else 'Medium'
            })
        
        return comparison
