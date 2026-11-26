from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import PermissionDenied
from django.db import transaction
from apps.budget_requests.domain.policies import ADMIN, MANAGER, is_admin
from apps.budget_requests.models import UserWorkflowProfile

User = get_user_model()

@transaction.atomic
def provision_manager(*, actor, username, email, first_name, last_name, temporary_password):
    if not is_admin(actor):
        raise PermissionDenied("Only an application admin may provision managers.")
    user = User(username=username.strip(), email=email.strip(), first_name=first_name.strip(), last_name=last_name.strip(), is_active=True, is_staff=False, is_superuser=False)
    user.full_clean(exclude=["password"])
    validate_password(temporary_password, user)
    user.set_password(temporary_password)
    user.save()
    group, _ = Group.objects.get_or_create(name=MANAGER)
    user.groups.set([group])
    UserWorkflowProfile.objects.create(user=user, must_change_password=True, created_by=actor)
    return user
