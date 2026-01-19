from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Investigation, InvestigationNote, InvestigationAction
from .forms import InvestigationNoteForm, InvestigationResolutionForm


@login_required
def investigator_dashboard(request):
    """Investigator's main dashboard"""
    if request.user.role not in ['INVESTIGATOR', 'ADMIN']:
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    # Get investigations
    if request.user.role == 'INVESTIGATOR':
        investigations = Investigation.objects.filter(investigator=request.user)
    else:
        investigations = Investigation.objects.all()
    
    # Group by status
    pending = investigations.filter(status='PENDING')
    in_progress = investigations.filter(status='IN_PROGRESS')
    completed = investigations.filter(status='COMPLETED')
    
    context = {
        'pending': pending.select_related('claim', 'claim__customer'),
        'in_progress': in_progress.select_related('claim', 'claim__customer'),
        'completed': completed.select_related('claim', 'claim__customer')[:10],
        'total_pending': pending.count(),
        'total_in_progress': in_progress.count(),
    }
    
    return render(request, 'investigations/dashboard.html', context)


@login_required
def investigation_detail(request, investigation_id):
    """View investigation details"""
    investigation = get_object_or_404(Investigation, id=investigation_id)
    
    # Check permissions
    if request.user.role == 'INVESTIGATOR' and investigation.investigator != request.user:
        messages.error(request, 'Access denied.')
        return redirect('investigations:dashboard')
    
    claim = investigation.claim
    fraud_score = getattr(claim, 'fraud_score', None)
    
    # Handle note form
    note_form = InvestigationNoteForm()
    resolution_form = InvestigationResolutionForm(instance=investigation)
    
    if request.method == 'POST':
        if 'add_note' in request.POST:
            note_form = InvestigationNoteForm(request.POST)
            if note_form.is_valid():
                note = note_form.save(commit=False)
                note.investigation = investigation
                note.investigator = request.user
                note.save()
                
                # Log action
                InvestigationAction.objects.create(
                    investigation=investigation,
                    user=request.user,
                    action_type='NOTE_ADDED',
                    details={'note_preview': note.note_text[:100]}
                )
                
                messages.success(request, 'Note added successfully.')
                return redirect('investigations:detail', investigation_id=investigation.id)
        
        elif 'update_status' in request.POST:
            new_status = request.POST.get('status')
            if new_status in ['PENDING', 'IN_PROGRESS', 'COMPLETED']:
                old_status = investigation.status
                investigation.status = new_status
                investigation.save()
                
                InvestigationAction.objects.create(
                    investigation=investigation,
                    user=request.user,
                    action_type='STATUS_CHANGED',
                    details={'from': old_status, 'to': new_status}
                )
                messages.success(request, f'Status updated to {new_status}.')
                return redirect('investigations:detail', investigation_id=investigation.id)
    
    context = {
        'investigation': investigation,
        'claim': claim,
        'fraud_score': fraud_score,
        'notes': investigation.notes.all().order_by('-created_at'),
        'actions': investigation.actions.all().order_by('-timestamp')[:20],
        'note_form': note_form,
        'resolution_form': resolution_form,
        'images': claim.images.all(),
        'documents': claim.documents.all(),
    }
    
    return render(request, 'investigations/investigation_detail.html', context)


@login_required
def resolve_investigation(request, investigation_id):
    """Resolve an investigation"""
    investigation = get_object_or_404(Investigation, id=investigation_id)
    
    if request.user.role not in ['INVESTIGATOR', 'ADMIN']:
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = InvestigationResolutionForm(request.POST, instance=investigation)
        if form.is_valid():
            investigation = form.save(commit=False)
            investigation.status = 'COMPLETED'
            investigation.resolution_date = timezone.now()
            investigation.save()
            
            # Update claim status
            claim = investigation.claim
            if investigation.resolution == 'APPROVED':
                claim.status = 'APPROVED'
            elif investigation.resolution == 'REJECTED':
                claim.status = 'REJECTED'
            claim.save()
            
            # Log action
            InvestigationAction.objects.create(
                investigation=investigation,
                user=request.user,
                action_type='RESOLVED',
                details={'resolution': investigation.resolution}
            )
            
            messages.success(request, f'Investigation resolved as {investigation.resolution}.')
            return redirect('investigations:dashboard')
    
    return redirect('investigations:detail', investigation_id=investigation.id)
