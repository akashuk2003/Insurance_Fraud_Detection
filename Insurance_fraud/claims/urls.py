from django.urls import path
from . import views

app_name = 'claims'

urlpatterns = [
    path('submit/', views.submit_claim, name='submit'),
    path('list/', views.claim_list, name='list'),
    path('my-claims/', views.my_claims, name='my_claims'),
    path('<int:claim_id>/', views.claim_detail, name='detail'),
]
