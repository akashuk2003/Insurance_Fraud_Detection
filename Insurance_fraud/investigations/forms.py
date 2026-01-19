from django import forms
from .models import Investigation, InvestigationNote


class InvestigationNoteForm(forms.ModelForm):
    """Form for adding investigation notes"""
    
    class Meta:
        model = InvestigationNote
        fields = ('note_text', 'is_internal')
        widgets = {
            'note_text': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'is_internal': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class InvestigationResolutionForm(forms.ModelForm):
    """Form for resolving investigations"""
    
    class Meta:
        model = Investigation
        fields = ('resolution', 'resolution_notes')
        widgets = {
            'resolution': forms.Select(attrs={'class': 'form-control'}),
            'resolution_notes': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }
