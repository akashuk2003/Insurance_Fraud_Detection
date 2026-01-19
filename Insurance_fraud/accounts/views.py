from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, ProfileUpdateForm
from .models import CustomUser


class UserRegistrationView(CreateView):
    """User registration view"""
    model = CustomUser
    form_class = UserRegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')
    
    def form_valid(self, form):
        messages.success(self.request, 'Registration successful! Please login.')
        return super().form_valid(form)


class CustomLoginView(LoginView):
    """Custom login view"""
    template_name = 'accounts/login.html'
    
    def get_success_url(self):
        return reverse_lazy('accounts:dashboard')


@login_required
def dashboard_view(request):
    """Route users to role-specific dashboards"""
    user = request.user
    
    if user.role == 'CUSTOMER':
        return redirect('claims:my_claims')
    elif user.role == 'AGENT':
        return redirect('claims:list')
    elif user.role == 'INVESTIGATOR':
        return redirect('investigations:dashboard')
    elif user.role == 'ADMIN':
        return redirect('analytics:dashboard')
    else:
        return render(request, 'accounts/dashboard.html')


@login_required
def profile_view(request):
    """User profile view"""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    
    return render(request, 'accounts/profile.html', {'form': form})
