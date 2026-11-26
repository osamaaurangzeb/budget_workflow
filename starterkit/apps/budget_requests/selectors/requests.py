from django.db.models import Sum
from apps.budget_requests.models import BudgetRequest

def client_requests(user): return BudgetRequest.objects.filter(requester=user)
def all_requests(): return BudgetRequest.objects.select_related('requester','reviewer').all()
def request_detail(pk): return BudgetRequest.objects.select_related('requester','reviewer').get(pk=pk)
def manager_requests(): return all_requests()
def admin_metrics():
    qs=BudgetRequest.objects
    pending=qs.filter(status='PENDING').aggregate(total=Sum('amount'))['total'] or 0
    approved=qs.filter(status='APPROVED').aggregate(total=Sum('amount'))['total'] or 0
    rejected=qs.filter(status='REJECTED').aggregate(total=Sum('amount'))['total'] or 0
    return {'pending_amount':str(pending),'approved_amount':str(approved),'rejected_amount':str(rejected),'pending_count':qs.filter(status='PENDING').count(),'approved_count':qs.filter(status='APPROVED').count(),'rejected_count':qs.filter(status='REJECTED').count(),'total_count':qs.count()}
