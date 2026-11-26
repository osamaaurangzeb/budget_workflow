from django.shortcuts import redirect
from apps.budget_requests.domain.policies import is_manager
from apps.budget_requests.models import UserWorkflowProfile

class ForceManagerPasswordChangeMiddleware:
    """Require password rotation for newly provisioned Managers, even if a group was assigned outside the app UI."""
    exempt_paths=("/account/change-password/","/logout/","/admin/login/","/register/","/django-admin/")
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        user=getattr(request,"user",None)
        if user and user.is_authenticated and is_manager(user) and not any(request.path.startswith(p) for p in self.exempt_paths):
            profile,created=UserWorkflowProfile.objects.get_or_create(user=user,defaults={"must_change_password":True})
            if created or profile.must_change_password:
                return redirect("manager_password_change")
        return self.get_response(request)
