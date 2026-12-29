# ServiceDesk – IT Service Management System

A Django-based IT Service Management (ITSM) platform designed to help organizations manage support tickets, technical issues, service requests, and customer communication through a centralized system.

## Project Overview

ServiceDesk provides an organized platform where customers can raise support tickets, managers can assign tickets to teams and agents, and support agents can track and resolve customer issues.

The application uses role-based access control to provide different functionalities according to user responsibilities.

## Key Features

- **Role-Based Access Control:** Separate access for Super Admin, Company Admin, Manager, Agent, and Customer.
- **Organization Management:** Manage organizations and their departments.
- **Department & Team Management:** Create departments, teams, and manage team members.
- **Ticket Management:** Create, view, update, and manage support tickets.
- **Ticket Assignment:** Assign tickets to departments, teams, and support agents.
- **Priority Management:** Manage ticket priorities.
- **Status Tracking:** Track tickets through different stages of resolution.
- **Ticket Comments:** Maintain communication and updates on tickets.
- **File Attachments:** Upload and manage ticket-related attachments with extension/size validation and authorized downloads.
- **Real-Time Ticket Notifications:** Live topbar notification center, unread badge, toast alerts, desktop OS notifications, and read-state tracking on ticket creation, assignment, updates, and escalation.
- **Email Notifications:** Automated SMTP/console email dispatch on ticket creation, assignment, status/comment updates, and escalation.
- **Ticket Escalation Management:** Level 1 (Manager Review) & Level 2 (Urgent Executive) escalation workflows with automatic priority bump, audit comments, and instant alerts.
- **Advanced Analytics & Reporting:** Role-scoped analytics dashboard (`/analytics/`) with time-window filters, priority/category/department breakdowns, agent workload metrics, and formula-safe CSV export.
- **Improved Dashboard Insights:** Resolution rate, active backlog, escalated ticket tracking, and priority progress bars directly on the workspace dashboard.
- **REST API Integration:** Token-authenticated JSON API (`/api/v1/`) with Bearer token management (`/api-tokens/`) for querying, creating, escalating, commenting on tickets, and reading analytics.

## User Roles

| Role | Responsibilities | Accessible Pages & Actions |
|---|---|---|
| Super Admin | Manage the overall platform and organizations | Organizations (`/organization/home`, add/update/toggle), Create Company Admin, All Tickets |
| Company Admin | Manage organization structure, users, and support ops | Dashboard, Organizations, Departments, Teams & Members, Categories, Add Users, Support Tickets, Assign Agent |
| Manager | Coordinate teams, categories, users, and triage | Dashboard, Organization View, Teams & Members, Categories, Add Users, Support Tickets, Assign Agent |
| Support Agent (Employee) | Work assigned tickets and post status updates | Dashboard, Assigned Tickets, Ticket Details, Post Comment & Status Update, Escalate, Create Ticket, Categories, API Tokens |
| Customer | Raise support requests and track resolution | Dashboard, My Tickets, Create Ticket & Attachments, Own Ticket Details, Escalate, Activity Updates, API Tokens |

## Screenshots

| Landing Page | Sign In (English Green Particles) |
|---|---|
| ![Landing Page](docs/screenshots/landing.png) | ![Sign In](docs/screenshots/login.png) |

| Admin Support Queue | Agent Ticket Update | Customer Portal |
|---|---|---|
| ![Admin Support Queue](docs/screenshots/admin-queue.png) | ![Agent Ticket Update](docs/screenshots/agent-update.png) | ![Customer Dashboard](docs/screenshots/customer-dashboard.png) |

## User Flow

End-to-end role-based workflow across onboarding, ticket creation, triage/assignment, and resolution:

```mermaid
flowchart TD
    classDef allUsers fill:#4f46e5,stroke:#312e81,color:#ffffff,rx:16,ry:16
    classDef adminMgr fill:#0f172a,stroke:#334155,color:#ffffff,rx:16,ry:16
    classDef agentRole fill:#059669,stroke:#064e3b,color:#ffffff,rx:16,ry:16
    classDef customerRole fill:#ea580c,stroke:#9a3412,color:#ffffff,rx:16,ry:16

    subgraph Legend["Role Legend"]
        direction LR
        L_ALL["All Authenticated Users"]:::allUsers
        L_ADMIN["Admin / Manager"]:::adminMgr
        L_AGENT["Support Agent"]:::agentRole
        L_CUST["Customer"]:::customerRole
    end

    Start(["Landing Page"]):::allUsers --> AuthCheck{"Signed in?"}
    AuthCheck -- "No" --> Login["Sign In (/accounts/)"]:::allUsers
    Login --> AuthValid{"Valid credentials?"}
    AuthValid -- "No" --> LoginErr["Show Login Error"]:::allUsers --> Login
    AuthValid -- "Yes" --> Dash["Role-Based Dashboard (/dashboard)"]:::allUsers
    AuthCheck -- "Yes" --> Dash

    Dash --> RoleBranch{"User Role?"}

    %% Super Admin / Company Admin / Manager Administration
    RoleBranch -- "Super Admin" --> OrgMgmt["Manage Organizations (/organization/home)"]:::adminMgr
    OrgMgmt --> CreateOrg["Add / Update / Toggle Organization"]:::adminMgr
    OrgMgmt --> AddCoAdmin["Create Company Admin (/accounts/sign_up)"]:::adminMgr

    RoleBranch -- "Company Admin / Manager" --> TeamMgmt["Manage Departments, Teams & Members"]:::adminMgr
    TeamMgmt --> CatMgmt["Manage Ticket Categories"]:::adminMgr
    TeamMgmt --> AddUsers["Add Managers, Agents & Customers"]:::adminMgr

    %% Ticket Creation Flow
    RoleBranch -- "Customer / Staff" --> RaiseCheck{"Need to raise a ticket?"}
    RaiseCheck -- "Yes" --> CreateTkt["Create Ticket + Attachments (/tickets/create_tickets)"]:::customerRole
    CreateTkt --> TktOpen["Ticket Created (Status: OPEN)"]:::allUsers

    %% Ticket Queue & Triage Flow
    RaiseCheck -- "No" --> Queue["Filterable Ticket Queue (/tickets/view_assigned_tickets)"]:::allUsers
    TktOpen --> Queue
    Queue --> SearchFilter["Filter by Status Pills or Search Query"]:::allUsers
    SearchFilter --> ViewDetail["Ticket Detail & Attachments (/tickets/view_ticket/id)"]:::allUsers

    ViewDetail --> AssignCheck{"Admin/Manager needs to assign?"}
    AssignCheck -- "Yes" --> AssignForm["Assign Ticket (/tickets/assign_to_agents/id)"]:::adminMgr
    AssignForm --> AjaxDept["Select Department -> AJAX Load Teams"]:::adminMgr
    AjaxDept --> AjaxTeam["Select Team -> AJAX Load Agents"]:::adminMgr
    AjaxTeam --> TktAssigned["Ticket Assigned (Status: ASSIGNED)"]:::adminMgr

    %% Agent Resolution Flow
    TktAssigned --> AgentWork["Agent Opens Ticket Queue"]:::agentRole
    AssignCheck -- "Agent Update" --> AgentWork
    AgentWork --> AddComment["Add Comment & Update Status (/tickets/ticket_comment/id)"]:::agentRole
    AddComment --> StatusChoice{"Next Status?"}
    StatusChoice -- "IN_PROGRESS / PENDING" --> AgentWork
    StatusChoice -- "RESOLVED / CLOSED" --> Done(["Ticket Completed"]):::agentRole
```

## Technology Stack

- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript, Bootstrap
- **Database:** PostgreSQL
- **Database Interaction:** Django ORM
- **Version Control:** Git & GitHub

## Project Structure

```text
ServiceDesk/
│
├── accounts/
├── config/
├── core/
├── organization/
├── tickets/
├── static/
├── templates/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/skyahiya-16/ServiceDesk.git
cd ServiceDesk
```

### 2. Create a virtual environment

```bash
python -m venv env
```

Activate it on Windows:

```bash
env\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure your local settings:

```env
DJANGO_SECRET_KEY=your-secret-key
DB_NAME=servicedesk_db
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5433
```

Make sure PostgreSQL is running and the configured database exists.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

### 8. Desktop & Background Laptop Notifications

1. **In-Browser / Minimized Window / Installed PWA Alerts:** Open the notification bell dropdown in the topbar and click **Enable** next to `Laptop OS alerts` (or install ServiceDesk via Chrome/Edge **Install App** from `/manifest.webmanifest` + `/sw.js`).
2. **Even When the Browser Is Completely Closed:** Run the zero-dependency background notifier on the laptop alongside the server:
   ```bash
   python manage.py run_notifier --email your-email@example.com
   ```
   *(Dispatches native Windows tray notifications, macOS `osascript` banners, or Linux `notify-send` alerts for unread tickets.)*

## Production Deployment (Docker & PaaS)

### Docker Compose (Recommended)

1. Copy `.env.example` to `.env` and set `DJANGO_SECRET_KEY`, `DB_PASSWORD`, `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS`:
   ```bash
   cp .env.example .env
   ```
2. Build and launch PostgreSQL + Gunicorn + WhiteNoise:
   ```bash
   docker compose up --build -d
   ```
3. Verify health check:
   ```bash
   curl http://localhost:8000/health/
   ```

### PaaS (Render / Railway / Fly.io)
- Uses `Procfile` (`migrate` release command + `gunicorn config.wsgi:application`) and `whitenoise` for compressed static asset serving.

## REST API v1 Endpoints

Generate a personal Bearer token in the UI at `/api-tokens/` or exchange credentials via `POST /api/v1/auth/token/`:

- `GET /api/v1/health/` — API health check
- `POST /api/v1/auth/token/` — Exchange `{"email", "password"}` for a Bearer token
- `GET /api/v1/tickets/` — List role-scoped tickets (`?status=`, `?priority=`, `?escalated=1`, `?q=`)
- `POST /api/v1/tickets/` — Create a support ticket
- `GET /api/v1/tickets/<id>/` — Ticket detail and activity comments
- `POST /api/v1/tickets/<id>/escalate/` — Escalate ticket (`{"level": 1|2, "reason": "..."}`)
- `POST /api/v1/tickets/<id>/comments/` — Assigned agent status & comment update
- `GET /api/v1/analytics/summary/` — Role-scoped analytics summary (`?days=7|30|90`)

## Author

**Yahiya Shaikh**

GitHub: [skyahiya-16](https://github.com/skyahiya-16)

---

*ServiceDesk – Simplifying IT Support and Ticket Management.*