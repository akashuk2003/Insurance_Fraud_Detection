from django.contrib import admin
from .models import MLModel, AnalyticsSnapshot


@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    list_display = ['model_name', 'version', 'accuracy', 'f1_score', 'is_active', 'trained_date']
    list_filter = ['model_name', 'is_active', 'trained_date']
    search_fields = ['model_name', 'version']
    readonly_fields = ['trained_date']
    
    fieldsets = (
        ('Model Information', {
            'fields': ('model_name', 'version', 'model_file_path', 'is_active')
        }),
        ('Performance Metrics', {
            'fields': ('accuracy', 'precision', 'recall', 'f1_score')
        }),
        ('Training Details', {
            'fields': ('trained_date', 'training_samples', 'feature_count', 'notes')
        }),
    )


@admin.register(AnalyticsSnapshot)
class AnalyticsSnapshotAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_claims', 'fraud_detected', 'fraud_rate', 'avg_risk_score']
    list_filter = ['date']
    search_fields = ['date']
    readonly_fields = ['created_at']
