from django.contrib import admin
from .models import BudgetRequest, UserWorkflowProfile, BudgetRequestAuditEvent
@admin.register(BudgetRequest)
class BudgetRequestAdmin(admin.ModelAdmin):
    list_display=("title","amount","status","requester","reviewer","created_at")
    list_filter=("status","created_at")
    search_fields=("title","requester__username","requester__email")
    readonly_fields=("created_at","updated_at","reviewed_at")
@admin.register(UserWorkflowProfile)
class UserWorkflowProfileAdmin(admin.ModelAdmin):
    list_display=("user","must_change_password","created_by","created_at")
@admin.register(BudgetRequestAuditEvent)
class BudgetRequestAuditEventAdmin(admin.ModelAdmin):
    list_display=("request_id_snapshot","request_title_snapshot","action","actor","created_at")
    readonly_fields=tuple(f.name for f in BudgetRequestAuditEvent._meta.fields)
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
