from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Extended User model with role-based access control"""
    
    ROLE_CHOICES = (
        ('CUSTOMER', 'Customer'),
        ('AGENT', 'Insurance Agent'),
        ('INVESTIGATOR', 'Fraud Investigator'),
        ('ADMIN', 'Administrator'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CUSTOMER')
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_customer(self):
        return self.role == 'CUSTOMER'
    
    def is_agent(self):
        return self.role == 'AGENT'
    
    def is_investigator(self):
        return self.role == 'INVESTIGATOR'
    
    def is_admin_user(self):
        return self.role == 'ADMIN'
