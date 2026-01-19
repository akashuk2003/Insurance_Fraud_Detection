from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.admin_dashboard, name='dashboard'),
    path('api/fraud-trends/', views.fraud_trends_api, name='fraud_trends'),
    path('api/risk-distribution/', views.risk_distribution_api, name='risk_distribution'),
]
