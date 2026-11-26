from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies=[('budget_requests','0001_initial'),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[migrations.CreateModel(name='BudgetRequestAuditEvent',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('request_id_snapshot',models.PositiveIntegerField(db_index=True)),('request_title_snapshot',models.CharField(max_length=200)),('action',models.CharField(max_length=20)),('old_status',models.CharField(blank=True,max_length=10)),('new_status',models.CharField(blank=True,max_length=10)),('metadata',models.JSONField(blank=True,default=dict)),('created_at',models.DateTimeField(auto_now_add=True)),('actor',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL))],options={'ordering':['-created_at']})]
