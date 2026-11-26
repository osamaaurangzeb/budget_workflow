from django.contrib.auth.models import AbstractBaseUser, AnonymousUser

from apps.admin_panel.domain import policies


def get_admin_navigation(*, actor: AbstractBaseUser | AnonymousUser) -> list[dict]:
    """
    Sidebar entries the actor may open, grouped by `section`.

    Items reference Django route names; the frontend resolves them to URLs.
    """

    from apps.budget_requests.domain import policies as budget_policies
    if budget_policies.is_client(actor):
        return [{"section": "Budget", "label": "My Requests", "icon": "dashboard", "route": "budget_client_dashboard"}]
    if budget_policies.is_manager(actor):
        return [{"section": "Budget", "label": "Review Queue", "icon": "dashboard", "route": "budget_manager_dashboard"}]
    if budget_policies.is_admin(actor):
        items = [{"section": "Budget", "label": "Executive Budget", "icon": "dashboard", "route": "budget_admin_dashboard"}]
        if policies.can_access_admin(actor):
            items.append({"section": "Management", "label": "Users", "icon": "users", "route": "admin_users"})
            items.append({"section": "Management", "label": "Groups", "icon": "groups", "route": "admin_groups"})
        return items
    if not policies.can_access_admin(actor):
        return []

    items = [
        {"section": "Overview", "label": "Dashboard", "icon": "dashboard", "route": "admin_dashboard"},
    ]
    if policies.can_view_users(actor):
        items.append({"section": "Management", "label": "Users", "icon": "users", "route": "admin_users"})
    if policies.can_view_groups(actor):
        items.append({"section": "Management", "label": "Groups", "icon": "groups", "route": "admin_groups"})
    return items
