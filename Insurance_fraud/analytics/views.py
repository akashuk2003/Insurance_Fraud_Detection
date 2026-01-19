from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Avg, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import timedelta
from claims.models import Claim
from fraud_detection.models import FraudScore
from investigations.models import Investigation
from analytics.models import MLModel, AnalyticsSnapshot
from accounts.models import CustomUser


@login_required
def admin_dashboard(request):
    """Admin analytics dashboard with ML metrics"""
    if request.user.role != 'ADMIN':
        from django.contrib import messages
        from django.shortcuts import redirect
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    # Date range (last 30 days)
    end_date = timezone.now()
    start_date = end_date - timedelta(days=30)
    
    # Basic stats
    total_claims = Claim.objects.count()
    recent_claims = Claim.objects.filter(submission_date__gte=start_date).count()
    
    # Fraud stats
    fraud_scores = FraudScore.objects.all()
    high_risk = fraud_scores.filter(risk_level='HIGH').count()
    medium_risk = fraud_scores.filter(risk_level='MEDIUM').count()
    low_risk = fraud_scores.filter(risk_level='LOW').count()
    
    avg_risk_score = fraud_scores.aggregate(avg=Avg('final_risk_score'))['avg'] or 0
    
    # Investigation stats
    pending_investigations = Investigation.objects.filter(status='PENDING').count()
    completed_investigations = Investigation.objects.filter(status='COMPLETED').count()
    
    # Recent high-risk claims
    high_risk_claims = Claim.objects.filter(
        fraud_score__risk_level='HIGH'
    ).select_related('customer', 'fraud_score').order_by('-submission_date')[:5]
    
    # ML Model performance from saved CSV
    ml_model_metrics = []
    import os
    import csv
    metrics_path = 'ml_models/saved_models/model_comparison.csv'
    if os.path.exists(metrics_path):
        try:
            with open(metrics_path, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    ml_model_metrics.append({
                        'name': row.get('model_name', row.get('', 'Unknown')),
                        'accuracy': float(row.get('accuracy', 0)) * 100,
                        'precision': float(row.get('precision', 0)) * 100,
                        'recall': float(row.get('recall', 0)) * 100,
                        'f1_score': float(row.get('f1_score', 0)) * 100,
                        'roc_auc': float(row.get('roc_auc', 0)) * 100,
                    })
        except Exception as e:
            print(f"Error loading ML metrics: {e}")
    
    # ML Model from database
    ml_models = MLModel.objects.filter(is_active=True)
    
    # Investigator stats
    investigators = CustomUser.objects.filter(role='INVESTIGATOR').annotate(
        case_count=Count('investigations')
    )
    
    context = {
        'total_claims': total_claims,
        'recent_claims': recent_claims,
        'high_risk': high_risk,
        'medium_risk': medium_risk,
        'low_risk': low_risk,
        'avg_risk_score': round(avg_risk_score, 1),
        'pending_investigations': pending_investigations,
        'completed_investigations': completed_investigations,
        'high_risk_claims': high_risk_claims,
        'ml_models': ml_models,
        'ml_model_metrics': ml_model_metrics,
        'investigators': investigators,
    }
    
    return render(request, 'analytics/admin_dashboard.html', context)


@login_required
def fraud_trends_api(request):
    """API endpoint for fraud trends (Chart.js)"""
    # Monthly fraud trends
    trends = Claim.objects.annotate(
        month=TruncMonth('submission_date')
    ).values('month').annotate(
        total=Count('id'),
        high_risk=Count('fraud_score', filter=FraudScore.objects.filter(risk_level='HIGH'))
    ).order_by('month')[:12]
    
    labels = [t['month'].strftime('%b %Y') if t['month'] else 'N/A' for t in trends]
    total_data = [t['total'] for t in trends]
    
    return JsonResponse({
        'labels': labels,
        'datasets': [{
            'label': 'Total Claims',
            'data': total_data,
            'borderColor': 'rgb(75, 192, 192)',
            'tension': 0.1
        }]
    })


@login_required
def risk_distribution_api(request):
    """API endpoint for risk distribution (Chart.js)"""
    fraud_scores = FraudScore.objects.values('risk_level').annotate(count=Count('id'))
    
    data = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0}
    for item in fraud_scores:
        data[item['risk_level']] = item['count']
    
    return JsonResponse({
        'labels': ['Low Risk', 'Medium Risk', 'High Risk'],
        'data': [data['LOW'], data['MEDIUM'], data['HIGH']],
        'backgroundColor': ['#28a745', '#ffc107', '#dc3545']
    })
