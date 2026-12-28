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
- **File Attachments:** Upload and manage ticket-related attachments.
- **Dashboard:** View ticket statistics and relevant information.

## User Roles

| Role | Responsibilities |
|---|---|
| Super Admin | Manage the overall system and organizations |
| Company Admin | Manage company departments and users |
| Manager | Manage teams and assign tickets |
| Agent | Handle assigned tickets and resolve issues |
| Customer | Create tickets and track their progress |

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

## Future Improvements

- Real-time ticket notifications.
- Email notifications.
- Advanced analytics and reporting.
- Ticket escalation management.
- REST API integration.
- Improved dashboard insights.

## Author

**Yahiya Shaikh**

GitHub: [skyahiya-16](https://github.com/skyahiya-16)

---

*ServiceDesk – Simplifying IT Support and Ticket Management.*