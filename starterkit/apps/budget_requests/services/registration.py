from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import transaction
from apps.budget_requests.domain.policies import CLIENT

User = get_user_model()


@transaction.atomic
def register_client(*, username, email, first_name, last_name, password):
    username = username.strip()
    email = email.strip().lower()

    errors = {}
    if User.objects.filter(username__iexact=username).exists():
        errors["username"] = ["This username is already taken."]
    if email and User.objects.filter(email__iexact=email).exists():
        errors["email"] = ["This email address is already registered."]
    if errors:
        raise ValidationError(errors)

    user = User(
        username=username,
        email=email,
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        is_active=True,
        is_staff=False,
        is_superuser=False,
    )
    user.full_clean(exclude=["password"])
    validate_password(password, user)
    user.set_password(password)
    user.save()
    group, _ = Group.objects.get_or_create(name=CLIENT)
    user.groups.set([group])
    return user
