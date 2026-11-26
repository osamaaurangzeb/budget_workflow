from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from apps.budget_requests.models import BudgetRequest
from apps.budget_requests.domain.policies import can_edit_request, can_review, can_delete_request

User = get_user_model()

class WorkflowPolicyTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(username="client", password="Strong-pass-123")
        self.manager = User.objects.create_user(username="manager", password="Strong-pass-123")
        self.admin = User.objects.create_superuser(username="admin", password="Strong-pass-123", email="admin@example.test")
        for user, group_name in ((self.client_user,"Client"),(self.manager,"Manager")):
            group, _ = Group.objects.get_or_create(name=group_name); user.groups.add(group)
        self.request = BudgetRequest.objects.create(title="Equipment", amount="100.00", justification="Needed", requester=self.client_user)
    def test_client_can_edit_only_own_pending_request(self):
        self.assertTrue(can_edit_request(self.client_user, self.request))
        self.assertFalse(can_edit_request(self.manager, self.request))
    def test_manager_can_review_pending_request(self):
        self.assertTrue(can_review(self.manager, self.request))
        self.assertFalse(can_review(self.client_user, self.request))
    def test_admin_delete_policy(self):
        self.assertTrue(can_delete_request(self.admin, self.request))
        self.assertFalse(can_delete_request(self.manager, self.request))

from django.core.exceptions import PermissionDenied, ValidationError
from apps.budget_requests.services.requests import create_request, review_request, update_request, withdraw_request, delete_request

class WorkflowServiceTests(WorkflowPolicyTests):
    def test_create_client_request_and_audit(self):
        from apps.budget_requests.models import BudgetRequestAuditEvent
        obj=create_request(actor=self.client_user,title='Laptop',amount='500.00',justification='Development')
        self.assertEqual(obj.requester,self.client_user)
        self.assertEqual(obj.status,'PENDING')
        self.assertEqual(BudgetRequestAuditEvent.objects.filter(action='CREATED').count(),1)
    def test_client_cannot_create_as_manager(self):
        with self.assertRaises(PermissionDenied): create_request(actor=self.manager,title='x',amount='1',justification='y')
    def test_rejection_note_required(self):
        with self.assertRaises(ValidationError): review_request(actor=self.manager,request_id=self.request.pk,decision='REJECTED')
    def test_reject_and_final_state_cannot_be_reviewed_again(self):
        obj=review_request(actor=self.manager,request_id=self.request.pk,decision='REJECTED',feedback='Not justified')
        self.assertEqual(obj.status,'REJECTED')
        with self.assertRaises(PermissionDenied): review_request(actor=self.manager,request_id=obj.pk,decision='APPROVED')
    def test_amount_validation(self):
        with self.assertRaises(ValidationError): create_request(actor=self.client_user,title='bad',amount='-1',justification='x')
    def test_client_cannot_edit_other_user_request(self):
        other=User.objects.create_user(username='other',password='Strong-pass-123');g,_=Group.objects.get_or_create(name='Client');other.groups.add(g)
        with self.assertRaises(PermissionDenied): update_request(actor=other,request_id=self.request.pk,title='x',amount='1',justification='x')
    def test_admin_delete_is_audited(self):
        from apps.budget_requests.models import BudgetRequestAuditEvent
        delete_request(actor=self.admin,request_id=self.request.pk)
        self.assertFalse(BudgetRequest.objects.filter(pk=self.request.pk).exists())
        self.assertTrue(BudgetRequestAuditEvent.objects.filter(action='ADMIN_DELETED').exists())
