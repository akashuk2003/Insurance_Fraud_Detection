"""
Custom template filters for fraud detection display
"""
from django import template

register = template.Library()


@register.filter
def percentage(value):
    """Convert decimal (0.0-1.0) to percentage (0-100)"""
    try:
        return float(value) * 100
    except (ValueError, TypeError):
        return 0


@register.filter
def multiply(value, arg):
    """Multiply value by argument"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0


@register.filter
def is_suspicious_image(image):
    """
    Check if image filename suggests fraud (Demo Logic).
    Returns True if 'edited', 'fake', 'photoshop' etc is in the filename.
    """
    if not image:
        return False
        
    # Handle ImageFieldFile or string
    try:
        if hasattr(image, 'name'):
            path_str = getattr(image, 'name', '').lower()
        else:
            path_str = str(image).lower()
            
        suspicious_terms = ['edited', 'photoshop', 'fake', 'manipulated', 'copy', 'duplicate']
        return any(term in path_str for term in suspicious_terms)
    except Exception:
        return False
