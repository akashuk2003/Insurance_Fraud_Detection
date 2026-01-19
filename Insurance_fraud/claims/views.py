from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Claim, ClaimImage, ClaimDocument
from .forms import ClaimSubmissionForm
from fraud_detection.orchestrator import FraudDetectionOrchestrator


@login_required
def submit_claim(request):
    """Submit a new insurance claim"""
    if request.user.role != 'CUSTOMER':
        messages.error(request, 'Only customers can submit claims.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = ClaimSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            # Create claim
            claim = form.save(commit=False)
            claim.customer = request.user
            claim.save()
            
            # Handle image uploads
            images = request.FILES.getlist('images')
            for image in images:
                ClaimImage.objects.create(claim=claim, image=image)
            
            # Handle document uploads
            documents = request.FILES.getlist('documents')
            for doc in documents:
                ClaimDocument.objects.create(
                    claim=claim,
                    document=doc,
                    document_type='OTHER'  # Customer can update later if needed
                )
            
            # Run fraud detection
            orchestrator = FraudDetectionOrchestrator()
            fraud_score = orchestrator.run_full_analysis(claim)
            
            messages.success(request, f'Claim {claim.claim_id} submitted successfully!')
            return redirect('claims:detail', claim_id=claim.id)
    else:
        form = ClaimSubmissionForm()
    
    return render(request, 'claims/submit_claim.html', {'form': form})


@login_required
def claim_list(request):
    """List all claims (filtered by role)"""
    user = request.user
    
    if user.role == 'CUSTOMER':
        claims = Claim.objects.filter(customer=user)
        template = 'claims/my_claims.html'
    elif user.role in ['AGENT', 'ADMIN']:
        claims = Claim.objects.all()
        template = 'claims/claim_list.html'
    else:
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    # Add fraud scores
    claims = claims.select_related('fraud_score', 'customer').order_by('-submission_date')
    
    return render(request, template, {'claims': claims})


@login_required
def my_claims(request):
    """Customer's own claims"""
    if request.user.role != 'CUSTOMER':
        return redirect('claims:list')
    
    claims = Claim.objects.filter(customer=request.user).select_related('fraud_score').order_by('-submission_date')
    return render(request, 'claims/my_claims.html', {'claims': claims})


@login_required
def claim_detail(request, claim_id):
    """View claim details with fraud analysis"""
    claim = get_object_or_404(Claim, id=claim_id)
    
    # Check permissions
    user = request.user
    if user.role == 'CUSTOMER' and claim.customer != user:
        messages.error(request, 'Access denied.')
        return redirect('claims:my_claims')
    
    # Get fraud score
    fraud_score = getattr(claim, 'fraud_score', None)
    
    # Get model comparison
    model_comparison = None
    if fraud_score and user.role in ['AGENT', 'INVESTIGATOR', 'ADMIN']:
        orchestrator = FraudDetectionOrchestrator()
        model_comparison = orchestrator.get_model_comparison(claim)
    
    context = {
        'claim': claim,
        'fraud_score': fraud_score,
        'model_comparison': model_comparison,
        'images': claim.images.all(),
        'documents': claim.documents.all(),
    }
    
    return render(request, 'claims/claim_detail.html', context)
