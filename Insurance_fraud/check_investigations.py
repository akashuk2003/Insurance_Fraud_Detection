import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Insurance_fraud.settings')
django.setup()

from investigations.models import Investigation
from claims.models import Claim

print("Checking Investigations...")
all_inv = Investigation.objects.all()
print(f"Total Investigations: {all_inv.count()}")

pending = Investigation.objects.filter(status='PENDING')
print(f"Pending: {pending.count()}")

in_progress = Investigation.objects.filter(status='IN_PROGRESS')
print(f"In Progress: {in_progress.count()}")

completed = Investigation.objects.filter(status='COMPLETED')
print(f"Completed: {completed.count()}")

print("\nListing all statuses found:")
for inv in all_inv:
    print(f"ID: {inv.id}, Claim: {inv.claim.claim_id}, Status: '{inv.status}'")
