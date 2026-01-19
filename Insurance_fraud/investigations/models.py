from django.db import models
from django.conf import settings
from claims.models import Claim


class Investigation(models.Model):
    """Investigation case for suspicious claims"""
    
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
    )
    
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    )
    
    RESOLUTION_CHOICES = (
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('ESCALATED', 'Escalated'),
        ('PENDING', 'Pending'),
    )
    
    claim = models.OneToOneField(Claim, on_delete=models.CASCADE, related_name='investigation')
    investigator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='investigations',
        limit_choices_to={'role': 'INVESTIGATOR'}
    )
    
    assigned_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    
    resolution = models.CharField(max_length=20, choices=RESOLUTION_CHOICES, default='PENDING')
    resolution_date = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'Investigation'
        verbose_name_plural = 'Investigations'
        ordering = ['-assigned_date']
    
    def __str__(self):
        return f"Investigation - {self.claim.claim_id}"


class InvestigationNote(models.Model):
    """Notes added during investigation"""
    
    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='notes')
    investigator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    note_text = models.TextField()
    is_internal = models.BooleanField(default=False, help_text="Internal notes visible only to admins")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Investigation Note'
        verbose_name_plural = 'Investigation Notes'
        ordering = ['created_at']
    
    def __str__(self):
        return f"Note by {self.investigator.username} - {self.created_at}"


class InvestigationAction(models.Model):
    """Audit trail for investigation actions"""
    
    ACTION_TYPE_CHOICES = (
        ('ASSIGNED', 'Assigned'),
        ('NOTE_ADDED', 'Note Added'),
        ('STATUS_CHANGED', 'Status Changed'),
        ('PRIORITY_CHANGED', 'Priority Changed'),
        ('RESOLVED', 'Resolved'),
        ('ESCALATED', 'Escalated'),
    )
    
    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='actions')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=30, choices=ACTION_TYPE_CHOICES)
    details = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Investigation Action'
        verbose_name_plural = 'Investigation Actions'
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.get_action_type_display()} - {self.timestamp}"
