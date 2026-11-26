
# Budget Request & Approval System

A Django and React application for managing budget requests
through a role-based approval workflow. Clients can submit
and track requests, Managers review and approve or reject
them, and Administrators manage users and oversee requests.

## Features

### User accounts and roles

- Public registration is available for Client accounts only.
- User roles are assigned on the server, not through the
  public registration form.
- Manager accounts are created by Administrators through
  the user management panel.
- Newly assigned Managers must change their initial
  password before accessing the application.
- Administrators have access to user management and
  budget request oversight.

### Budget requests

- Clients can submit budget requests with a title,
  description and amount in USD.
- Clients can view their own requests and track their
  current status.
- Pending requests can be edited or withdrawn.
- Requests cannot be modified after they have been
  approved or rejected.
- Managers can review pending requests, approve them
  or reject them.
- A rejection requires a review note.
- Administrators can view and delete budget requests.

### Validation and access control

- Username and email conflicts are reported against
  their respective fields during registration.
- Email addresses are normalized before registration.
- Role-based access checks are enforced on the backend.
- Request ownership is checked before client operations.
- Review actions are restricted to pending requests.
- Request amounts are handled using decimal values.
- Request amounts are displayed in USD format.

## Technology stack

| Component | Technology |
|---|---|
| Backend | Django 6 |
| Frontend | React 18 |
| Frontend integration | Inertia.js 2 |
| UI components | shadcn/ui |
| Styling | Tailwind CSS |
| Frontend tooling | Vite 7 |
| Database | Django-supported database |
| Background jobs | Celery and Redis |

## Roles and permissions

### Client

Clients can:

- Register through the public registration page.
- Create budget requests.
- View their own budget requests.
- Edit requests while they are pending.
- Withdraw requests while they are pending.

Clients cannot review requests, manage other users
or access administrative operations.

### Manager

Managers can:

- View budget requests submitted by clients.
- Review pending requests.
- Approve requests.
- Reject requests with a review note.
- View requests and their review status.

Manager accounts are created by an Administrator.
Managers must change their initial password before
using the application.

### Administrator

Administrators can:

- Manage application users.
- Assign workflow roles.
- Create Manager accounts.
- View budget requests across the application.
- Delete budget requests.
- Access administrative functionality.

Superusers are treated as Administrators within
the budget request workflow.

## Request lifecycle

Requests follow the workflow below:

1. A Client submits a budget request.
2. The request is created with a Pending status.
3. A Manager reviews the request.
4. The Manager either approves or rejects it.
5. If rejected, a review note is required.
6. Once reviewed, the request cannot be changed
   by the Client.

Clients can edit or withdraw a request only while
it is Pending.

## Project structure

```text
starterkit/
├── main/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── apps/
│   ├── admin_panel/
│   ├── budget_requests/
│   │   ├── api/
│   │   ├── services/
│   │   ├── selectors/
│   │   ├── domain/
│   │   ├── dto/
│   │   └── tests/
│   └── system/
├── frontend/
│   ├── Pages/
│   │   └── BudgetRequests/
│   ├── Components/
│   ├── Layouts/
│   └── ...
├── templates/
└── manage.py
```

The budget request application separates HTTP handling,
business logic, data queries and permission rules.

- `api/` handles incoming requests and responses.
- `services/` contains application operations.
- `selectors/` contains database queries.
- `domain/` contains role and permission policies.
- `dto/` contains data structures used between layers.
- `tests/` contains application tests.

## Requirements

- Python 3.12 or later
- Node.js 20.19 or later
- npm
- uv
- Redis (for background jobs)

## Installation

Clone the repository:

```bash
git clone https://github.com/osamaaurangzeb/budget_workflow.git
cd django-react-boilerplate
```

Install the Python dependencies:

```bash
uv sync
```

Apply the database migrations:

```bash
cd starterkit
uv run python manage.py migrate
```

Create the workflow groups:

```bash
uv run python manage.py setup_budget_roles
```

Create an Administrator account:

```bash
uv run python manage.py createsuperuser
```

Start the Django server:

```bash
uv run python manage.py runserver
```

## Frontend setup

Open another terminal and navigate to the frontend:

```bash
cd starterkit/frontend
npm install
npm run dev
```

The application is available at:

- Application: http://127.0.0.1:8000/
- Django Admin: http://127.0.0.1:8000/admin/

## Running tests

Run the Django tests from the `starterkit` directory:

```bash
uv run python manage.py test
```

Run frontend checks from the frontend directory:

```bash
npm run lint
npm test
```

## Notes

- PostgreSQL is recommended where row-level locking
  is required. SQLite is suitable for local development
  but does not provide equivalent locking behavior.
- Request amounts use decimal values and are displayed
  in USD.
- Manager accounts should be created through the
  application user management interface.
- Review operations are handled through application
  services to keep validation and business rules
  outside the HTTP views.

## License

MIT
