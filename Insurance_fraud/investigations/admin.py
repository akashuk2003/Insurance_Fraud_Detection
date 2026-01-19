from django.contrib import admin
from .models import Investigation, InvestigationNote, InvestigationAction


class InvestigationNoteInline(admin.TabularInline):
    model = InvestigationNote
    extra = 0
    readonly_fields = ['investigator', 'created_at']


class InvestigationActionInline(admin.TabularInline):
    model = InvestigationAction
    extra = 0
    readonly_fields = ['user', 'action_type', 'details', 'timestamp']


@admin.register(Investigation)
class InvestigationAdmin(admin.ModelAdmin):
    list_display = ['claim', 'investigator', 'status', 'priority', 'resolution', 'assigned_date']
    list_filter = ['status', 'priority', 'resolution', 'assigned_date']
    search_fields = ['claim__claim_id', 'investigator__username']
    readonly_fields = ['assigned_date', 'resolution_date']
    inlines = [InvestigationNoteInline, InvestigationActionInline]
    
    fieldsets = (
        ('Investigation Details', {
            'fields': ('claim', 'investigator', 'assigned_date')
        }),
        ('Status', {
            'fields': ('status', 'priority')
        }),
        ('Resolution', {
            'fields': ('resolution', 'resolution_date', 'resolution_notes')
        }),
    )


@admin.register(InvestigationNote)
class InvestigationNoteAdmin(admin.ModelAdmin):
    list_display = ['investigation', 'investigator', 'is_internal', 'created_at']
    list_filter = ['is_internal', 'created_at']
    search_fields = ['investigation__claim__claim_id', 'note_text']


@admin.register(InvestigationAction)
class InvestigationActionAdmin(admin.ModelAdmin):
    list_display = ['investigation', 'user', 'action_type', 'timestamp']
    list_filter = ['action_type', 'timestamp']
    search_fields = ['investigation__claim__claim_id']
