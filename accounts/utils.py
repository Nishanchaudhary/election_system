from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date
import re

def validate_citizenship_number(value):
    """
    Validate Nepali citizenship number format
    Format: XXX-XXX-XXXXX or similar patterns
    """
    pattern = r'^\d{1,3}-\d{1,3}-\d{4,10}$'
    if not re.match(pattern, value):
        raise ValidationError(
            'Citizenship number must be in format: XXX-XXX-XXXXX (e.g., 123-456-78901)'
        )

def validate_age(date_of_birth):
    """
    Validate that the person is at least 18 years old
    """
    today = date.today()
    age = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
    
    if age < 18:
        raise ValidationError('You must be at least 18 years old to register as a voter.')
    
    return age