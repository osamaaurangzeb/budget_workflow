"""
URL configuration for main project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from main.views import home
from apps.admin_panel.api.admin_views import dashboard
from apps.admin_panel.api.auth_views import login_view, logout_view
from apps.admin_panel.api.group_views import (
    group_create,
    group_delete,
    group_edit,
    group_list,
)
from apps.budget_requests.api.auth_views import register_view, manager_password_change
from apps.admin_panel.api.user_views import (
    user_create,
    user_delete,
    user_edit,
    user_list,
)

urlpatterns = [
    path("register/", register_view, name="client_register"),
    path("account/change-password/", manager_password_change, name="manager_password_change"),
    path("", home, name="home"),
    path("django-admin/", admin.site.urls),
    # Inertia-powered admin
    path("admin/login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("admin/", dashboard, name="admin_dashboard"),
    path("admin/users/", user_list, name="admin_users"),
    path("admin/users/create/", user_create, name="admin_user_create"),
    path("admin/users/<int:user_id>/edit/", user_edit, name="admin_user_edit"),
    path("admin/users/<int:user_id>/delete/", user_delete, name="admin_user_delete"),
    path("admin/groups/", group_list, name="admin_groups"),
    path("admin/groups/create/", group_create, name="admin_group_create"),
    path("admin/groups/<int:group_id>/edit/", group_edit, name="admin_group_edit"),
    path("admin/groups/<int:group_id>/delete/", group_delete, name="admin_group_delete"),
]

# Budget-request workflow routes
from apps.budget_requests.api import request_views as budget_views
urlpatterns += [
    path("budget/", budget_views.dashboard, name="budget_dashboard"),
    path("budget/client/", budget_views.client_dashboard, name="budget_client_dashboard"),
    path("budget/create/", budget_views.create, name="budget_create"),
    path("budget/<int:request_id>/edit/", budget_views.edit, name="budget_edit"),
    path("budget/<int:request_id>/withdraw/", budget_views.withdraw, name="budget_withdraw"),
    path("manager/budget-requests/", budget_views.manager_dashboard, name="budget_manager_dashboard"),
    path("manager/budget-requests/<int:request_id>/<str:decision>/", budget_views.review, name="budget_review"),
    path("admin/budget-requests/", budget_views.admin_dashboard, name="budget_admin_dashboard"),
    path("admin/budget-requests/<int:request_id>/delete/", budget_views.admin_delete, name="budget_admin_delete"),
]
