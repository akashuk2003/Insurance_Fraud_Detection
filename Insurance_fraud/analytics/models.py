from django.db import models


class MLModel(models.Model):
    """Machine Learning Model registry"""
    
    MODEL_TYPE_CHOICES = (
        ('LOGISTIC_REGRESSION', 'Logistic Regression'),
        ('RANDOM_FOREST', 'Random Forest'),
        ('XGBOOST', 'XGBoost'),
    )
    
    model_name = models.CharField(max_length=50, choices=MODEL_TYPE_CHOICES, unique=True)
    version = models.CharField(max_length=20, default='1.0')
    trained_date = models.DateField(auto_now_add=True)
    
    # Performance metrics
    accuracy = models.FloatField(default=0.0)
    precision = models.FloatField(default=0.0)
    recall = models.FloatField(default=0.0)
    f1_score = models.FloatField(default=0.0)
    
    # Model file path
    model_file_path = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    
    # Additional metadata
    training_samples = models.IntegerField(default=0)
    feature_count = models.IntegerField(default=0)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'ML Model'
        verbose_name_plural = 'ML Models'
        ordering = ['-trained_date']
    
    def __str__(self):
        return f"{self.get_model_name_display()} (v{self.version})"


class AnalyticsSnapshot(models.Model):
    """Daily analytics snapshot for trend analysis"""
    
    date = models.DateField(unique=True)
    
    # Claim statistics
    total_claims = models.IntegerField(default=0)
    fraud_detected = models.IntegerField(default=0)
    fraud_rate = models.FloatField(default=0.0, help_text="Percentage of fraudulent claims")
    
    # Risk statistics
    avg_risk_score = models.FloatField(default=0.0)
    high_risk_count = models.IntegerField(default=0)
    medium_risk_count = models.IntegerField(default=0)
    low_risk_count = models.IntegerField(default=0)
    
    # Financial statistics
    total_claim_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    flagged_claim_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Analytics Snapshot'
        verbose_name_plural = 'Analytics Snapshots'
        ordering = ['-date']
    
    def __str__(self):
        return f"Analytics for {self.date}"
