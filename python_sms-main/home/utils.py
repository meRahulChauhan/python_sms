# utils.py (recommended location: project root or home/utils.py)
from django.http import JsonResponse          # For AJAX error responses
from django.shortcuts import redirect         # For redirecting to login page

def admin_required(view_func):
    """
    Decorator to restrict a view to admin users only.
    Checks session role set during login.
    """
    def wrapper(request, *args, **kwargs):
        # Get the role from session (set in login view)
        role = request.session.get('role')
        
        # If not admin
        if role != 'admin':
            # Check if request is AJAX (your forms use JSON)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                # Return JSON error (for your existing AJAX forms)
                return JsonResponse({'error': 'Admin access required'}, status=403)
            else:
                # Normal page request — redirect to login
                return redirect('home:login')
        
        # If admin, allow the original view to run
        return view_func(request, *args, **kwargs)
    
    return wrapper
