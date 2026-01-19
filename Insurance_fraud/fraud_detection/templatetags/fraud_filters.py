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
