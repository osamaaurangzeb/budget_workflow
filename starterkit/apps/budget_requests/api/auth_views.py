from django.contrib import messages
from django.core.cache import cache
import hashlib
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import redirect
from django.views.decorators.http import require_http_methods
from inertia import render
from apps.budget_requests.services.registration import register_client
from apps.admin_panel.api.request_utils import get_request_data, parse_str, client_ip

@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.user.is_authenticated: return redirect("budget_dashboard")
    if request.method == "GET":
        return render(request, "Auth/Register", {"form": {"username":"", "email":"", "first_name":"", "last_name":"", "password":"", "confirm_password":""}, "errors":{}})
    data = get_request_data(request)
    form = {k:parse_str(data.get(k)) for k in ("username","email","first_name","last_name","password","confirm_password")}
    errors = {}
    ip_digest = hashlib.sha256(client_ip(request).encode()).hexdigest()
    throttle_key = f"client-registration:{ip_digest}"
    if cache.get(throttle_key, 0) >= 10:
        errors["non_field_errors"] = ["Registration attempts exceeded. Please try again later."]
    if form["password"] != form["confirm_password"]: errors["confirm_password"] = ["Passwords do not match."]
    try:
        if not errors:
            cache.add(throttle_key, 0, timeout=3600)
            cache.incr(throttle_key)
            register_client(username=form["username"],email=form["email"],first_name=form["first_name"],last_name=form["last_name"],password=form["password"])
    except Exception as exc:
        from django.core.exceptions import ValidationError
        if isinstance(exc, ValidationError):
            if hasattr(exc, "message_dict"):
                errors.update(exc.message_dict)
            else:
                errors["non_field_errors"] = exc.messages
        else:
            errors["non_field_errors"] = ["Unable to create account. Check the submitted information."]
    if errors: return render(request, "Auth/Register", {"form":form,"errors":errors})
    messages.success(request, "Client account created. You can now sign in.")
    return redirect("login")

@login_required
@require_http_methods(["GET", "POST"])
def manager_password_change(request):
    profile = getattr(request.user, "workflow_profile", None)
    if not profile or not profile.must_change_password: return redirect("budget_dashboard")
    form = PasswordChangeForm(request.user, get_request_data(request) if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        profile.must_change_password = False
        profile.save(update_fields=["must_change_password"])
        update_session_auth_hash(request, user)
        messages.success(request, "Your password was changed successfully.")
        return redirect("budget_dashboard")
    errors = form.errors.get_json_data()
    return render(request, "Auth/ChangePassword", {"errors":errors})
