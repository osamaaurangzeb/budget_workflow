# Budget Request & Approval Workflow (implementation notes)

## Account policy
- Public signup creates Clients only and assigns the Client group on the server.
- Managers are created by privileged administrators in the existing Admin Panel user creation/edit flow, assigning the Manager group. When first provisioned, their workflow profile sets `must_change_password=True`.
- Manager first login is redirected to `/account/change-password/` until their password is rotated. The middleware blocks other application paths during that period.
- Initial Admin: use Django `createsuperuser`, then assign `BudgetAdmin` through Groups if the account is not a superuser. Superusers are recognized as BudgetAdmin for this workflow.
- Workflow roles are mutually exclusive during user provisioning/editing.

## Architecture
- `models.py`: BudgetRequest, UserWorkflowProfile, audit event snapshots.
- `domain/policies.py`: role and object-level permission rules.
- `services/requests.py`: validated transactional operations and audit recording.
- `selectors/requests.py`: dashboard/query aggregation.
- `api/request_views.py`: HTTP/inertia layer and authorization checks.
- React pages are under `frontend/Pages/BudgetRequests/`.

## Run
From repository root:

```bash
uv sync
cd starterkit
uv run python manage.py migrate
uv run python manage.py setup_budget_roles
uv run python manage.py createsuperuser
uv run python manage.py runserver
```
Frontend (separate terminal):

```bash
cd starterkit/frontend
npm install
npm run dev
```

## Production notes / trade-offs
- PostgreSQL is recommended for row-level-locking/concurrency guarantees. SQLite is convenient for starter development but does not provide equivalent `select_for_update` locking behavior.
- Money is stored as Decimal. Currency is currently assumed to be the organization's single currency; multi-currency support requires an explicit currency code and conversion/reporting rules.
- Client withdrawal physically deletes the pending request but records an audit snapshot. A mature financial system would generally use a WITHDRAWN lifecycle state and retention policy.
- Admin deletion is permanent as specified; a separate audit snapshot remains, but audit events are not yet a tamper-resistant external ledger.
- This feature is a starter implementation; verify the complete test suite, frontend build, migrations, deployment configuration and security review before production deployment.
