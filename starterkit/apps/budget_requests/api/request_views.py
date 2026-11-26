from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import redirect
from django.views.decorators.http import require_http_methods, require_POST
from inertia import render
from apps.admin_panel.api.request_utils import get_request_data, parse_str
from apps.budget_requests.domain import policies
from apps.budget_requests.models import BudgetRequest
from apps.budget_requests.selectors.requests import client_requests, manager_requests, all_requests, admin_metrics
from apps.budget_requests.services import requests as svc

def _error_messages(exc): return exc.messages if isinstance(exc,ValidationError) else [str(exc)]
def _request_props(obj):
 return {'id':obj.pk,'title':obj.title,'amount':str(obj.amount),'justification':obj.justification,'status':obj.status,'requester':obj.requester.get_full_name() or obj.requester.username,'requester_id':obj.requester_id,'reviewer':obj.reviewer.get_full_name() if obj.reviewer else None,'feedback':obj.reviewer_feedback,'created_at':obj.created_at.isoformat(),'reviewed_at':obj.reviewed_at.isoformat() if obj.reviewed_at else None}
@login_required
@require_http_methods(['GET'])
def dashboard(request):
 if policies.is_admin(request.user): return redirect('budget_admin_dashboard')
 if policies.is_manager(request.user): return redirect('budget_manager_dashboard')
 if policies.is_client(request.user): return redirect('budget_client_dashboard')
 raise PermissionDenied
@login_required
@require_http_methods(['GET'])
def client_dashboard(request):
 if not policies.is_client(request.user): raise PermissionDenied
 rows=[_request_props(x) for x in client_requests(request.user)]
 return render(request,'BudgetRequests/Client/Dashboard',{'requests':rows,'stats':{'count':len(rows),'pending':sum(x['status']=='PENDING' for x in rows),'approved':sum(x['status']=='APPROVED' for x in rows),'rejected':sum(x['status']=='REJECTED' for x in rows)}})
@login_required
@require_http_methods(['GET','POST'])
def create(request):
 if not policies.is_client(request.user): raise PermissionDenied
 form={'title':'','amount':'','justification':''}; errors={}
 if request.method=='POST':
  data=get_request_data(request); form={k:parse_str(data.get(k)) for k in form}
  try: svc.create_request(actor=request.user,**form); messages.success(request,'Budget request submitted.'); return redirect('budget_client_dashboard')
  except (ValidationError,PermissionDenied) as e: errors={'non_field_errors':_error_messages(e)}
 return render(request,'BudgetRequests/Client/Create',{'form':form,'errors':errors})
@login_required
@require_http_methods(['GET','POST'])
def edit(request,request_id):
 obj=client_requests(request.user).filter(pk=request_id).first()
 if not obj: raise Http404
 if not policies.can_edit_request(request.user,obj): raise PermissionDenied
 form={'title':obj.title,'amount':str(obj.amount),'justification':obj.justification}; errors={}
 if request.method=='POST':
  data=get_request_data(request); form={k:parse_str(data.get(k)) for k in form}
  try: svc.update_request(actor=request.user,request_id=request_id,**form); messages.success(request,'Request updated.'); return redirect('budget_client_dashboard')
  except (ValidationError,PermissionDenied) as e: errors={'non_field_errors':_error_messages(e)}
 return render(request,'BudgetRequests/Client/Edit',{'request':_request_props(obj),'form':form,'errors':errors})
@login_required
@require_POST
def withdraw(request,request_id):
 try: svc.withdraw_request(actor=request.user,request_id=request_id); messages.success(request,'Pending request withdrawn.')
 except PermissionDenied: raise
 except BudgetRequest.DoesNotExist: raise Http404
 return redirect('budget_client_dashboard')
@login_required
@require_http_methods(['GET'])
def manager_dashboard(request):
 if not policies.is_manager(request.user): raise PermissionDenied
 rows=[_request_props(x) for x in manager_requests()]
 return render(request,'BudgetRequests/Manager/Dashboard',{'requests':rows,'pending_count':sum(x['status']=='PENDING' for x in rows)})
@login_required
@require_POST
def review(request,request_id,decision):
 if decision not in ('approve','reject'): raise Http404
 data=get_request_data(request); feedback=parse_str(data.get('feedback'))
 try: svc.review_request(actor=request.user,request_id=request_id,decision=BudgetRequest.Status.APPROVED if decision=='approve' else BudgetRequest.Status.REJECTED,feedback=feedback); messages.success(request,'Request '+decision+'d.')
 except BudgetRequest.DoesNotExist: raise Http404
 except (ValidationError,PermissionDenied) as e:
  if isinstance(e,PermissionDenied): raise
  messages.error(request,' '.join(_error_messages(e)))
 return redirect('budget_manager_dashboard')
@login_required
@require_http_methods(['GET'])
def admin_dashboard(request):
 if not policies.is_admin(request.user): raise PermissionDenied
 rows=[_request_props(x) for x in all_requests()]
 return render(request,'BudgetRequests/Admin/Dashboard',{'requests':rows,'metrics':admin_metrics()})
@login_required
@require_POST
def admin_delete(request,request_id):
 try: svc.delete_request(actor=request.user,request_id=request_id); messages.success(request,'Request permanently deleted.')
 except PermissionDenied: raise
 except BudgetRequest.DoesNotExist: raise Http404
 return redirect('budget_admin_dashboard')
