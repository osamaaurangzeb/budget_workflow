from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='BudgetRequest', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),('title', models.CharField(max_length=200)),('amount', models.DecimalField(decimal_places=2, max_digits=12)),('justification', models.TextField()),('status', models.CharField(choices=[('PENDING','Pending'),('APPROVED','Approved'),('REJECTED','Rejected')], default='PENDING', max_length=10)),('reviewer_feedback', models.TextField(blank=True)),('reviewed_at', models.DateTimeField(blank=True, null=True)),('created_at', models.DateTimeField(auto_now_add=True)),('updated_at', models.DateTimeField(auto_now=True)),('requester', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='budget_requests', to=settings.AUTH_USER_MODEL)),('reviewer', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='reviewed_budget_requests', to=settings.AUTH_USER_MODEL))], options={'ordering':['-created_at']}),
        migrations.AddIndex(model_name='budgetrequest', index=models.Index(fields=['status','created_at'], name='budget_req_status_created')),
        migrations.AddIndex(model_name='budgetrequest', index=models.Index(fields=['requester','created_at'], name='budget_req_requester_created')),
        migrations.CreateModel(name='UserWorkflowProfile', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),('must_change_password', models.BooleanField(default=False)),('created_at', models.DateTimeField(auto_now_add=True)),('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='provisioned_workflow_profiles', to=settings.AUTH_USER_MODEL)),('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='workflow_profile', to=settings.AUTH_USER_MODEL))]),
    ]
