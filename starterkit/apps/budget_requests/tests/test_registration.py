from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.budget_requests.services.registration import register_client
from apps.budget_requests.domain.policies import CLIENT, MANAGER
from django.core.exceptions import ValidationError

User=get_user_model()

class ClientRegistrationTests(TestCase):
 def test_public_registration_assigns_client_group_and_no_staff_privileges(self):
  u=register_client(username='newclient',email='new@example.test',first_name='New',last_name='Client',password='Strong-password-123!')
  self.assertFalse(u.is_staff);self.assertFalse(u.is_superuser);self.assertTrue(u.groups.filter(name=CLIENT).exists())
 def test_registration_does_not_assign_manager(self):
  u=register_client(username='another',email='another@example.test',first_name='A',last_name='B',password='Strong-password-123!')
  self.assertFalse(u.groups.filter(name=MANAGER).exists())
 def test_duplicate_username_is_field_error(self):
  User.objects.create_user(username='taken',email='one@example.test',password='Some-password-123!')
  with self.assertRaises(ValidationError) as context:
   register_client(username='taken',email='two@example.test',first_name='A',last_name='B',password='Strong-password-123!')
  self.assertIn('username',context.exception.message_dict)
 def test_duplicate_email_case_insensitive_is_field_error(self):
  User.objects.create_user(username='one',email='existing@example.test',password='Some-password-123!')
  with self.assertRaises(ValidationError) as context:
   register_client(username='two',email='EXISTING@example.test',first_name='A',last_name='B',password='Strong-password-123!')
  self.assertIn('email',context.exception.message_dict)
