from django.contrib import admin
from .models import FraudScore, FraudRule


@admin.register(FraudScore)
class FraudScoreAdmin(admin.ModelAdmin):
    list_display = ['claim', 'risk_level', 'final_risk_score', 'ml_probability', 'analysis_date']
    list_filter = ['risk_level', 'analysis_date']
    search_fields = ['claim__claim_id', 'claim__customer__username']
    readonly_fields = ['analysis_date', 'updated_at']
    
    fieldsets = (
        ('Claim Information', {
            'fields': ('claim', 'risk_level', 'analysis_date', 'updated_at')
        }),
        ('Stage Scores', {
            'fields': ('rule_based_score', 'ml_probability', 'image_risk_score', 'document_risk_score', 'final_risk_score')
        }),
        ('Explainability', {
            'fields': ('fraud_reasons', 'feature_importance'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FraudRule)
class FraudRuleAdmin(admin.ModelAdmin):
    list_display = ['rule_name', 'severity', 'is_active', 'created_at']
    list_filter = ['is_active', 'severity']
    search_fields = ['rule_name', 'rule_description']
