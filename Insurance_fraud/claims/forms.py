from django import forms
from .models import Claim, ClaimImage, ClaimDocument


class ClaimSubmissionForm(forms.ModelForm):
    """Form for submitting insurance claims"""
    
    # File upload fields (handled separately in the view)
    images = forms.FileField(
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        required=False,
        help_text='Upload images of damage/incident'
    )
    
    documents = forms.FileField(
        widget=forms.FileInput(attrs={'class': 'form-control'}),
        required=False,
        help_text='Upload supporting documents'
    )
    
    class Meta:
        model = Claim
        fields = ('policy_number', 'policy_start_date', 'claim_type', 'claim_amount',
                  'incident_date', 'incident_location', 'description')
        widgets = {
            'policy_start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'incident_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'policy_number': forms.TextInput(attrs={'class': 'form-control'}),
            'claim_type': forms.Select(attrs={'class': 'form-control'}),
            'claim_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'incident_location': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ClaimImageForm(forms.ModelForm):
    """Form for uploading claim images"""
    
    class Meta:
        model = ClaimImage
        fields = ('image',)


class ClaimDocumentForm(forms.ModelForm):
    """Form for uploading claim documents"""
    
    class Meta:
        model = ClaimDocument
        fields = ('document', 'document_type')
        widgets = {
            'document_type': forms.Select(attrs={'class': 'form-control'}),
        }
