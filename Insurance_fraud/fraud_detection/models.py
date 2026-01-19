from django.db import models
from claims.models import Claim


class FraudScore(models.Model):
    """Fraud analysis score for each claim"""
    
    RISK_LEVEL_CHOICES = (
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
    )
    
    claim = models.OneToOneField(Claim, on_delete=models.CASCADE, related_name='fraud_score')
    
    # Individual stage scores
    rule_based_score = models.FloatField(default=0.0, help_text="Score from rule-based detection (0-100)")
    ml_probability = models.FloatField(default=0.0, help_text="ML fraud probability (0-1)")
    image_risk_score = models.FloatField(default=0.0, help_text="Image analysis risk score (0-100)")
    document_risk_score = models.FloatField(default=0.0, help_text="Document verification risk score (0-100)")
    
    # Final scores
    final_risk_score = models.FloatField(default=0.0, help_text="Weighted final risk score (0-100)")
    risk_level = models.CharField(max_length=10, choices=RISK_LEVEL_CHOICES, default='LOW')
    
    # Explainability data
    fraud_reasons = models.JSONField(default=list, blank=True, help_text="List of fraud flags and reasons")
    feature_importance = models.JSONField(default=dict, blank=True, help_text="ML feature importance")
    
    # Metadata
    analysis_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Fraud Score'
        verbose_name_plural = 'Fraud Scores'
    
    def __str__(self):
        return f"Fraud Score for {self.claim.claim_id} - {self.risk_level}"
    
    def calculate_risk_level(self):
        """Determine risk level based on final score"""
        if self.final_risk_score >= 70:
            self.risk_level = 'HIGH'
        elif self.final_risk_score >= 40:
            self.risk_level = 'MEDIUM'
        else:
            self.risk_level = 'LOW'
    
    def get_fraud_summary(self):
        """Get human-readable fraud summary"""
        if not self.fraud_reasons:
            return "No fraud indicators detected."
        
        summary = []
        for reason in self.fraud_reasons:
            if isinstance(reason, dict) and 'description' in reason:
                summary.append(reason['description'])
            elif isinstance(reason, str):
                summary.append(reason)
        
        return "; ".join(summary) if summary else "No specific reasons."


class FraudRule(models.Model):
    """Configurable fraud detection rules"""
    
    rule_name = models.CharField(max_length=100, unique=True)
    rule_description = models.TextField()
    is_active = models.BooleanField(default=True)
    severity = models.IntegerField(default=5, help_text="Rule severity (1-10)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Fraud Rule'
        verbose_name_plural = 'Fraud Rules'
        ordering = ['-severity', 'rule_name']
    
    def __str__(self):
        return f"{self.rule_name} (Severity: {self.severity})"
