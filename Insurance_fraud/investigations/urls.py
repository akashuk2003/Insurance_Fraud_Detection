from django.urls import path
from . import views

app_name = 'investigations'

urlpatterns = [
    path('', views.investigator_dashboard, name='dashboard'),
    path('<int:investigation_id>/', views.investigation_detail, name='detail'),
    path('<int:investigation_id>/resolve/', views.resolve_investigation, name='resolve'),
]
