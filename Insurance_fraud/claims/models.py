from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid


class Claim(models.Model):
    """Insurance Claim Model"""
    
    CLAIM_TYPE_CHOICES = (
        ('AUTO', 'Auto Insurance'),
        ('HEALTH', 'Health Insurance'),
        ('PROPERTY', 'Property Insurance'),
        ('LIFE', 'Life Insurance'),
    )
    
    STATUS_CHOICES = (
        ('SUBMITTED', 'Submitted'),
        ('PENDING_REVIEW', 'Pending Review'),
        ('UNDER_INVESTIGATION', 'Under Investigation'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    
    # Unique claim identifier
    claim_id = models.CharField(max_length=20, unique=True, editable=False)
    
    # Customer information
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='claims',
        limit_choices_to={'role': 'CUSTOMER'}
    )
    
    # Policy information
    policy_number = models.CharField(max_length=50)
    policy_start_date = models.DateField()
    
    # Claim details
    claim_type = models.CharField(max_length=20, choices=CLAIM_TYPE_CHOICES)
    claim_amount = models.DecimalField(max_digits=10, decimal_places=2)
    incident_date = models.DateField()
    incident_location = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField()
    
    # Status and assignment
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='SUBMITTED')
    assigned_agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_claims',
        limit_choices_to={'role': 'AGENT'}
    )
    assigned_investigator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='investigating_claims',
        limit_choices_to={'role': 'INVESTIGATOR'}
    )
    
    # Timestamps
    submission_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-submission_date']
        verbose_name = 'Claim'
        verbose_name_plural = 'Claims'
    
    def __str__(self):
        return f"{self.claim_id} - {self.customer.username}"
    
    def save(self, *args, **kwargs):
        if not self.claim_id:
            # Generate unique claim ID: CLM-YYYYMMDD-XXXX
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = str(uuid.uuid4().hex)[:4].upper()
            self.claim_id = f"CLM-{date_str}-{random_str}"
        super().save(*args, **kwargs)
    
    @property
    def policy_age_days(self):
        """Calculate policy age in days"""
        return (self.incident_date - self.policy_start_date).days
    
    @property
    def is_high_risk(self):
        """Check if claim has high risk score"""
        if hasattr(self, 'fraud_score'):
            return self.fraud_score.risk_level == 'HIGH'
        return False


class ClaimImage(models.Model):
    """Images uploaded with claims"""
    
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='claim_images/%Y/%m/%d/')
    upload_date = models.DateTimeField(auto_now_add=True)
    analysis_result = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name = 'Claim Image'
        verbose_name_plural = 'Claim Images'
    
    def __str__(self):
        return f"Image for {self.claim.claim_id}"


class ClaimDocument(models.Model):
    """Documents uploaded with claims"""
    
    DOCUMENT_TYPE_CHOICES = (
        ('INSURANCE_POLICY', 'Insurance Policy'),
        ('ID_PROOF', 'ID Proof'),
        ('MEDICAL_REPORT', 'Medical Report'),
        ('POLICE_REPORT', 'Police Report'),
        ('INVOICE', 'Invoice/Bill'),
        ('OTHER', 'Other'),
    )
    
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='documents')
    document = models.FileField(upload_to='claim_documents/%Y/%m/%d/')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPE_CHOICES)
    upload_date = models.DateTimeField(auto_now_add=True)
    ocr_text = models.TextField(blank=True, null=True)
    fraud_flags = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name = 'Claim Document'
        verbose_name_plural = 'Claim Documents'
    
    def __str__(self):
        return f"{self.get_document_type_display()} for {self.claim.claim_id}"
