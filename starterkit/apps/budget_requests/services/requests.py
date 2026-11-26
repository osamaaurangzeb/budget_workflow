from decimal import Decimal, InvalidOperation
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from apps.budget_requests.domain import policies
from apps.budget_requests.models import BudgetRequest, BudgetRequestAuditEvent

def _audit(obj, actor, action, old='', new='', metadata=None):
    BudgetRequestAuditEvent.objects.create(request_id_snapshot=obj.pk,request_title_snapshot=obj.title,actor=actor,action=action,old_status=old,new_status=new,metadata=metadata or {})
def _amount(value):
    try: v=Decimal(str(value))
    except (InvalidOperation,TypeError): raise ValidationError('Enter a valid monetary amount.')
    if not v.is_finite() or v<=0: raise ValidationError('Amount must be greater than zero.')
    if v.as_tuple().exponent < -2: raise ValidationError('Amount supports a maximum of two decimal places.')
    if v>Decimal('9999999999.99'): raise ValidationError('Amount is too large.')
    return v
@transaction.atomic
def create_request(*,actor,title,amount,justification):
    if not policies.is_client(actor): raise PermissionDenied
    title=title.strip(); justification=justification.strip()
    if not title or len(title)>200: raise ValidationError('Title is required and must be at most 200 characters.')
    if not justification: raise ValidationError('Business justification is required.')
    obj=BudgetRequest.objects.create(requester=actor,title=title,amount=_amount(amount),justification=justification)
    _audit(obj,actor,'CREATED',new=obj.status)
    return obj
@transaction.atomic
def update_request(*,actor,request_id,title,amount,justification):
    obj=BudgetRequest.objects.select_for_update().get(pk=request_id)
    if not policies.can_edit_request(actor,obj): raise PermissionDenied
    title=title.strip(); justification=justification.strip()
    if not title or len(title)>200: raise ValidationError('Title is required and must be at most 200 characters.')
    if not justification: raise ValidationError('Business justification is required.')
    obj.title=title; obj.amount=_amount(amount); obj.justification=justification
    obj.save(update_fields=['title','amount','justification','updated_at']); _audit(obj,actor,'UPDATED',old=obj.status,new=obj.status)
    return obj
@transaction.atomic
def withdraw_request(*,actor,request_id):
    obj=BudgetRequest.objects.select_for_update().get(pk=request_id)
    if not policies.can_edit_request(actor,obj): raise PermissionDenied
    _audit(obj,actor,'WITHDRAWN',old=obj.status,metadata={'reason':'Client withdrawal','amount':str(obj.amount)})
    obj.delete()
@transaction.atomic
def review_request(*,actor,request_id,decision,feedback=''):
    obj=BudgetRequest.objects.select_for_update().get(pk=request_id)
    if not policies.can_review(actor,obj): raise PermissionDenied
    if decision not in (BudgetRequest.Status.APPROVED,BudgetRequest.Status.REJECTED): raise ValidationError('Invalid decision.')
    feedback=feedback.strip()
    if decision==BudgetRequest.Status.REJECTED and not feedback: raise ValidationError('Feedback is required when rejecting.')
    old=obj.status; obj.status=decision; obj.reviewer=actor; obj.reviewer_feedback=feedback; obj.reviewed_at=timezone.now()
    obj.save(update_fields=['status','reviewer','reviewer_feedback','reviewed_at','updated_at']); _audit(obj,actor,decision,old=old,new=decision,metadata={'feedback':feedback})
    return obj
@transaction.atomic
def delete_request(*,actor,request_id):
    obj=BudgetRequest.objects.select_for_update().get(pk=request_id)
    if not policies.can_delete_request(actor,obj): raise PermissionDenied
    _audit(obj,actor,'ADMIN_DELETED',old=obj.status,metadata={'amount':str(obj.amount)})
    obj.delete()
