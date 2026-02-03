import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Insurance_fraud.settings')
django.setup()

from investigations.models import Investigation
from claims.models import Claim
from django.contrib.auth import get_user_model

User = get_user_model()

# Get a claim that doesn't have an investigation or create one
# For safety, let's just find the first claim
claim = Claim.objects.first()

if claim:
    print(f"Using claim {claim.claim_id}")
    
    # Check if investigation exists
    inv, created = Investigation.objects.get_or_create(
        claim=claim,
        defaults={
            'status': 'PENDING',
            'priority': 'MEDIUM'
        }
    )
    
    if not created:
        print("Investigation already existed, updating to PENDING")
        inv.status = 'PENDING'
        inv.save()
    else:
        print("Created new PENDING investigation")
        
    print(f"Investigation {inv.id} is now {inv.status}")
else:
    print("No claims found to test with.")
