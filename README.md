# AgencyDesk – Agency & Client Project Management Platform

AgencyDesk is a multi-tenant project management platform designed for agencies to manage clients, projects, tasks, team members, working hours, and file approvals from one place.

It provides separate dashboards for agency users and clients, with role-based access control and tenant isolation to ensure that each agency can access only its own data.

## Features

### 1. Authentication & User Roles

- User registration and login using JWT authentication.
- Three roles:
  - `agency_admin` – manages agency projects, clients, and invitations, and can remove project members.
  - `agency_member` – works on assigned projects and tasks and logs working hours.
  - `client_user` – accesses assigned projects through the client portal.
- A user can have memberships in multiple agencies or clients.

### 2. Agency Dashboard

- View agency projects and clients.
- Create clients and projects.
- Create, update, and manage project tasks.
- Assign tasks to agency members.
- Set task priority, due date, status, and client visibility.
- View project-level task statistics and working hours.
- Remove project members while preserving historical records.

### 3. Client Portal

- Clients can view only their assigned projects.
- View client-visible tasks.
- Add comments to tasks.
- View and download shared task files.
- Approve files or request changes.

### 4. Task Management

- Create and update tasks.
- Track task status:
  - To Do
  - In Progress
  - Done
- Set task priority and due dates.
- Assign tasks to agency members.
- Control whether a task is visible to clients.

### 5. Time Tracking

- Agency members can log working hours against tasks.
- View time entries for a project.
- Calculate total project hours.
- Display working-hour summaries on project dashboards.

### 6. File Management & Approval

- Upload files and attach them to tasks.
- Download files with backend access-control checks.
- Track file approval status.
- Clients can approve files or request changes with comments.
- File visibility follows the visibility of the parent task.

### 7. Invitations

- Create invitations for agency members and client users.
- Resend pending invitations.
- Accept invitations using invitation tokens.
- Reuse existing user accounts to avoid duplicate accounts.
- Prevent duplicate membership creation during invitation acceptance.

### 8. Multi-Tenant Security

- Agencies have separate clients, projects, and memberships.
- API endpoints validate agency and client membership.
- Agency members can access only their assigned projects.
- Clients can access only client-visible tasks and comments.
- Internal comments and internal tasks are protected from client access.
- Resource access is checked on the backend.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite, CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT, Passlib, bcrypt |
| API Communication | Axios |
| API Testing | FastAPI Swagger UI, Python security test script |

---

## Project Structure

```text
AgencyDesk/
│
├── backend/
│   ├── migrations/
│   │   ├── versions/
│   │   └── env.py
│   ├── uploads/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── auth.py
│   ├── init_db.py
│   ├── test_db.py
│   ├── security_test.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── alembic.ini
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── api.js
│   ├── package.json
│   └── .env.example
│
├── DESIGN.md
├── README.md
└── .gitignore
```

---

## Prerequisites

Install the following before running the application:

- Python 3.10 or higher
- Node.js and npm
- PostgreSQL
- Git

---

## Installation & Setup

Follow these steps to run AgencyDesk locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AgencyDesk.git
cd AgencyDesk
```


### 2. Backend Setup

Open a terminal and navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate the environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a file named `.env` inside the `backend` directory.

Add the following configuration:

```env
DATABASE_URL=postgresql+psycopg://YOUR_DB_USER:YOUR_DB_PASSWORD@localhost:5432/agencydesk
SECRET_KEY=YOUR_GENERATED_SECRET_KEY
```

Replace:

- `YOUR_DB_USER` with your PostgreSQL username.
- `YOUR_DB_PASSWORD` with your PostgreSQL password.
- `YOUR_GENERATED_SECRET_KEY` with a securely generated random secret.

To generate a secret key using Python:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### 4. Create the PostgreSQL Database

Open PostgreSQL or connect through `psql` and execute:

```sql
CREATE DATABASE agencydesk;
```

The database tables will be created through Alembic migrations.

### 5. Run Database Migrations

Make sure you are inside the `backend` directory and your virtual environment is activated.

Run:

```bash
alembic upgrade head
```

This creates the required database tables.

### 6. Insert Demo Data

Run the seed script:

```bash
python seed.py
```

This inserts demo data for two agencies, including users, clients, projects, tasks, comments, and time entries.

The seed script can be run again without intentionally creating duplicate demo records.

### 7. Start the Backend Server

Run:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload
```

Backend URL:

```text
http://127.0.0.1:8001
```

Interactive API documentation:

```text
http://127.0.0.1:8001/docs
```

### 8. Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file inside the `frontend` directory:

```env
VITE_API_URL=http://127.0.0.1:8001
```

Start the frontend:

```bash
npm run dev
```

Open the application in your browser:

```text
http://localhost:5173
```

---

## Demo Login Credentials

The seed script creates two demo agencies with separate users and data.

**Demo password for all six accounts:**

```text
AgencyDesk@1234
```

| Role | Agency | Email |
|---|---|---|
| Agency Admin | Techno Solutions | techno_admin@demo.com |
| Agency Member | Techno Solutions | techno_member@demo.com |
| Client User | Techno Solutions | techno_client@demo.com |
| Agency Admin | Creative Works | creative_admin@demo.com |
| Agency Member | Creative Works | creative_member@demo.com |
| Client User | Creative Works | creative_client@demo.com |

Use these credentials to explore the different dashboards and role-based permissions.

---

## Database Design

The application uses PostgreSQL with SQLAlchemy ORM.

Main database tables:

| Table | Purpose |
|---|---|
| agencies | Stores agency information |
| users | Stores global user accounts |
| agency_memberships | Maps users to agencies and their roles |
| clients | Stores agency clients |
| client_memberships | Maps users to client portal access |
| projects | Stores agency projects |
| project_members | Stores project team memberships |
| tasks | Stores project tasks and visibility settings |
| comments | Stores task comments |
| time_entries | Stores working-hour records |
| task_files | Stores uploaded file information and approval status |
| invitations | Stores agency and client invitations |

Database schema changes are managed using Alembic migrations.

---

## API Documentation

AgencyDesk provides REST APIs through FastAPI.

Once the backend is running, access the interactive Swagger documentation at:

```text
http://127.0.0.1:8001/docs
```

Main API groups include:

- Authentication
- Agency and client management
- Project management
- Task management
- Client portal
- Comments
- Time tracking
- File uploads and downloads
- File approvals
- Project dashboards
- Team member management
- Invitations

Protected endpoints require a valid JWT access token.

---

## Security Testing

AgencyDesk includes a security test script that checks tenant isolation, project membership restrictions, and client visibility permissions.

Start the backend server and ensure the demo data has been seeded.

Open another terminal, navigate to the backend directory, and activate the virtual environment.

Run:

```bash
python security_test.py
```

The script tests:

- Cross-agency data isolation.
- Agency member project access.
- Client project access.
- Internal task and comment visibility.
- Client-visible task and comment access.

The test script uses the seeded demo accounts and does not modify application records.

The current security test script contains 14 checks, all of which passed during development.

---

## Security & Design Decisions

- JWT authentication protects user-specific endpoints.
- Agency and client memberships determine access permissions.
- Backend endpoints validate access to the requested agency, project, and task.
- Agency members can access only their assigned projects.
- Client portal APIs filter out internal tasks and internal comments.
- Clients cannot create internal comments, modify task status, or log working hours.
- File access follows the visibility of the parent task.
- Team member removal deletes project membership and clears task assignments while retaining historical comments and time entries.
- Invitation acceptance checks existing users and memberships to avoid duplicate accounts.

For additional architectural details, see [DESIGN.md](DESIGN.md).

---

## Author

**Shravani Korde**

GitHub: [Shravani2906](https://github.com/Shravani2906)