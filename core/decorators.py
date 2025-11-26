from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect
from functools import wraps

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Anda harus login terlebih dahulu')
            return redirect('login')
        
        if not hasattr(request.user, 'user_type') or request.user.user_type != 'admin':
            messages.error(request, 'Anda tidak memiliki akses ke halaman ini')
            return redirect('index')
        
        return view_func(request, *args, **kwargs)
    
    return _wrapped_view

def login_required_custom(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Anda harus login terlebih dahulu')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    
    return _wrapped_view