from django.contrib import admin
from .models import Claim, ClaimImage, ClaimDocument


class ClaimImageInline(admin.TabularInline):
    model = ClaimImage
    extra = 0
    readonly_fields = ['upload_date', 'analysis_result']


class ClaimDocumentInline(admin.TabularInline):
    model = ClaimDocument
    extra = 0
    readonly_fields = ['upload_date', 'ocr_text', 'fraud_flags']


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ['claim_id', 'customer', 'claim_type', 'claim_amount', 'status', 'submission_date']
    list_filter = ['status', 'claim_type', 'submission_date']
    search_fields = ['claim_id', 'customer__username', 'policy_number', 'description']
    readonly_fields = ['claim_id', 'submission_date', 'updated_at']
    inlines = [ClaimImageInline, ClaimDocumentInline]
    
    fieldsets = (
        ('Claim Information', {
            'fields': ('claim_id', 'customer', 'status')
        }),
        ('Policy Details', {
            'fields': ('policy_number', 'policy_start_date', 'claim_type')
        }),
        ('Incident Information', {
            'fields': ('incident_date', 'incident_location', 'claim_amount', 'description')
        }),
        ('Assignment', {
            'fields': ('assigned_agent', 'assigned_investigator')
        }),
        ('Timestamps', {
            'fields': ('submission_date', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ClaimImage)
class ClaimImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'claim', 'upload_date']
    list_filter = ['upload_date']
    search_fields = ['claim__claim_id']


@admin.register(ClaimDocument)
class ClaimDocumentAdmin(admin.ModelAdmin):
    list_display = ['id', 'claim', 'document_type', 'upload_date']
    list_filter = ['document_type', 'upload_date']
    search_fields = ['claim__claim_id']
