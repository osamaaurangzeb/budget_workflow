from django.core.exceptions import PermissionDenied
CLIENT="Client"; MANAGER="Manager"; ADMIN="BudgetAdmin"; ROLES=(CLIENT,MANAGER,ADMIN)
def has_role(user, role): return bool(user.is_authenticated and user.is_active and user.groups.filter(name=role).exists())
def is_client(user): return has_role(user, CLIENT)
def is_manager(user): return has_role(user, MANAGER)
def is_admin(user): return bool(user.is_authenticated and user.is_active and (user.is_superuser or has_role(user,ADMIN)))
def require_role(user, role):
    if not has_role(user,role): raise PermissionDenied
def can_view_request(user, obj): return is_admin(user) or is_manager(user) or (is_client(user) and obj.requester_id==user.pk)
def can_edit_request(user,obj): return is_client(user) and obj.requester_id==user.pk and obj.status=="PENDING"
def can_review(user,obj): return is_manager(user) and obj.status=="PENDING"
def can_delete_request(user,obj): return is_admin(user)
def can_view_manager(user): return is_manager(user)
def can_view_admin_dashboard(user): return is_admin(user)
