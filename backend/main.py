
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, update
from database import get_db
import secrets
from datetime import datetime, timedelta, timezone
from models import User, Agency, AgencyMembership, Client, Project, Task, ClientMembership, Comment, TimeEntry, TaskFile, ProjectMember, Invitation
from schemas import RegisterRequest, LoginRequest, TokenResponse, ClientCreate, ProjectCreate, ProjectResponse, TaskCreate, TaskUpdate, TaskResponse, ClientUserCreate, CommentCreate, CommentResponse, TimeEntryCreate, TimeEntryResponse, FileReview, InvitationCreate, InvitationResponse, InvitationAccept
from auth import hash_password, verify_password, create_access_token, get_current_user
import os
import uuid
from fastapi.responses import FileResponse



app = FastAPI(title="AgencyDesk API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Welcome to AgencyDesk API"}


@app.get("/health")
def health_check():
    return {"status": "OK"}


@app.post("/auth/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        User.email == data.email
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    agency = Agency(name=data.agency_name)

    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password)
    )

    db.add(agency)
    db.add(user)
    db.flush()

    membership = AgencyMembership(
        agency_id=agency.id,
        user_id=user.id,
        role="agency_admin"
    )

    db.add(membership)
    db.commit()

    return {"message": "Registration successful"}


@app.post("/auth/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@app.get("/auth/me")
def get_my_info(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email
    }

# Check whether user belongs to the agency
def check_agency_access(agency_id: int, user_id: int, db: Session):
    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == agency_id,
        AgencyMembership.user_id == user_id
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this agency"
        )

    return membership



# Create a client
@app.post("/agencies/{agency_id}/clients")
def create_client(
    agency_id: int,
    data: ClientCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == agency_id,
        AgencyMembership.user_id == user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role != "agency_admin":
        raise HTTPException(
            status_code=403,
            detail="Only agency admins can create clients"
        )

    existing_client = db.query(Client).filter(
        Client.agency_id == agency_id,
        func.lower(Client.name) == data.name.strip().lower()
    ).first()

    if existing_client:
        raise HTTPException(
            status_code=400,
            detail="Client with this name already exists."
        )

    client = Client(
        name=data.name,
        agency_id=agency_id
    )

    db.add(client)
    db.commit()
    db.refresh(client)

    return {
        "message": "Client created successfully",
        "client_id": client.id,
        "name": client.name
    }




# Get list of clients for an agency
@app.get("/agencies/{agency_id}/clients")
def get_clients(
    agency_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == agency_id,
        AgencyMembership.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this agency"
        )

    if membership.role == "agency_admin":
        clients = db.query(Client).filter(
            Client.agency_id == agency_id
        ).all()

    elif membership.role == "agency_member":
        clients = db.query(Client).join(
            Project,
            Project.client_id == Client.id
        ).join(
            ProjectMember,
            ProjectMember.project_id == Project.id
        ).filter(
            Client.agency_id == agency_id,
            ProjectMember.user_id == current_user.id
        ).distinct().all()

    else:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return [
        {"id": client.id, "name": client.name}
        for client in clients
    ]



# Create a project
@app.post(
    "/agencies/{agency_id}/projects",
    response_model=ProjectResponse
)
def create_project(
    agency_id: int,
    data: ProjectCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == agency_id,
        AgencyMembership.user_id == user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role != "agency_admin":
        raise HTTPException(
            status_code=403,
            detail="Only agency admins can create projects"
        )

    client = db.query(Client).filter(
        Client.id == data.client_id,
        Client.agency_id == agency_id
    ).first()

    if not client:
        raise HTTPException(
            status_code=404,
            detail="Client not found in this agency"
        )

    existing_project = db.query(Project).filter(
        Project.agency_id == agency_id,
        Project.client_id == data.client_id,
        func.lower(Project.name) == data.name.strip().lower()
    ).first()

    if existing_project:
        raise HTTPException(
            status_code=400,
            detail="Project with this name already exists for this client."
        )

    project = Project(
        agency_id=agency_id,
        client_id=data.client_id,
        name=data.name,
        description=data.description
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return project




# List projects belonging to an agency
@app.get(
    "/agencies/{agency_id}/projects",
    response_model=list[ProjectResponse]
)
def list_projects(
    agency_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == agency_id,
        AgencyMembership.user_id == user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role == "agency_admin":
        return db.query(Project).filter(
            Project.agency_id == agency_id
        ).all()

    if membership.role == "agency_member":
        return db.query(Project).join(
            ProjectMember,
            ProjectMember.project_id == Project.id
        ).filter(
            Project.agency_id == agency_id,
            ProjectMember.user_id == user.id
        ).all()

    raise HTTPException(status_code=403, detail="Access denied")




# Create a task
@app.post(
    "/projects/{project_id}/tasks",
    response_model=TaskResponse
)
def create_task(
    project_id: int,
    data: TaskCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == project.agency_id,
        AgencyMembership.user_id == user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role == "agency_member":
        project_membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user.id
        ).first()

        if not project_membership:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this project"
            )

    if data.assignee_id is not None:
        assignee_membership = db.query(AgencyMembership).filter(
            AgencyMembership.user_id == data.assignee_id,
            AgencyMembership.agency_id == project.agency_id
        ).first()

        if not assignee_membership:
            raise HTTPException(
                status_code=400,
                detail="Assignee does not belong to this agency"
            )

        project_assignee = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == data.assignee_id
        ).first()

        if not project_assignee:
            raise HTTPException(
                status_code=400,
                detail="Assignee is not a member of this project"
            )

    task = Task(
        project_id=project_id,
        title=data.title,
        description=data.description,
        priority=data.priority,
        assignee_id=data.assignee_id,
        due_date=data.due_date,
        is_client_visible=data.is_client_visible
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task




# List tasks in a project
@app.get(
    "/projects/{project_id}/tasks",
    response_model=list[TaskResponse]
)
def list_tasks(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == project.agency_id,
        AgencyMembership.user_id == user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role == "agency_member":
        project_membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user.id
        ).first()

        if not project_membership:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this project"
            )

    return db.query(Task).filter(
        Task.project_id == project_id
    ).all()




# Update a task
@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == project.agency_id,
        AgencyMembership.user_id == user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role == "agency_member":
        project_membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project.id,
            ProjectMember.user_id == user.id
        ).first()

        if not project_membership:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this project"
            )

    update_data = data.model_dump(exclude_unset=True)

    if "assignee_id" in update_data and update_data["assignee_id"] is not None:
        assignee_membership = db.query(AgencyMembership).filter(
            AgencyMembership.user_id == update_data["assignee_id"],
            AgencyMembership.agency_id == project.agency_id
        ).first()

        if not assignee_membership:
            raise HTTPException(
                status_code=400,
                detail="Assignee does not belong to this agency"
            )

        project_assignee = db.query(ProjectMember).filter(
            ProjectMember.project_id == project.id,
            ProjectMember.user_id == update_data["assignee_id"]
        ).first()

        if not project_assignee:
            raise HTTPException(
                status_code=400,
                detail="Assignee is not a member of this project"
            )

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


#Create a client portal user
@app.post("/clients/{client_id}/portal-users")
def create_client_user(
    client_id: int,
    data: ClientUserCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    client = db.query(Client).filter(
        Client.id == client_id
    ).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    membership = check_agency_access(
        client.agency_id, user.id, db
    )

    if membership.role != "agency_admin":
        raise HTTPException(
            status_code=403,
            detail="Only agency admins can invite client users"
        )

    existing_user = db.query(User).filter(
        User.email == data.email
    ).first()

    if existing_user:
        client_user = existing_user
    else:
        client_user = User(
            username=data.username,
            email=data.email,
            password_hash=hash_password(data.password)
        )
        db.add(client_user)
        db.flush()

    existing_membership = db.query(ClientMembership).filter(
        ClientMembership.user_id == client_user.id,
        ClientMembership.client_id == client_id
    ).first()

    if existing_membership:
        raise HTTPException(
            status_code=400,
            detail="User already belongs to this client"
        )

    client_membership = ClientMembership(
        user_id=client_user.id,
        client_id=client_id
    )

    db.add(client_membership)
    db.commit()

    return {
        "message": "Client portal user created successfully",
        "user_id": client_user.id,
        "client_id": client_id
    }


# List projects available to the logged-in client
@app.get("/portal/projects", response_model=list[ProjectResponse])
def client_projects(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return (
        db.query(Project)
        .join(
            ClientMembership,
            ClientMembership.client_id == Project.client_id
        )
        .filter(ClientMembership.user_id == user.id)
        .all()
    )


# List client-visible tasks in a project
@app.get(
    "/portal/projects/{project_id}/tasks",
    response_model=list[TaskResponse]
)
def client_project_tasks(
    project_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    # Verify that this client user has access to the project
    project_access = (
        db.query(Project)
        .join(
            ClientMembership,
            ClientMembership.client_id == Project.client_id
        )
        .filter(
            Project.id == project_id,
            ClientMembership.user_id == user.id
        )
        .first()
    )

    if not project_access:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    # Return only client-visible tasks
    return db.query(Task).filter(
        Task.project_id == project_id,
        Task.is_client_visible == True
    ).all()


# Create a comment on a task
@app.post("/tasks/{task_id}/comments", response_model=CommentResponse)
def create_comment(
    task_id: int,
    data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    client_membership = db.query(ClientMembership).filter(
        ClientMembership.user_id == current_user.id,
        ClientMembership.client_id == project.client_id
    ).first()

    if membership:
        if membership.role == "agency_member":
            project_membership = db.query(ProjectMember).filter(
                ProjectMember.project_id == project.id,
                ProjectMember.user_id == current_user.id
            ).first()

            if not project_membership:
                raise HTTPException(
                    status_code=403,
                    detail="You are not assigned to this project"
                )

        elif membership.role != "agency_admin":
            raise HTTPException(status_code=403, detail="Access denied")

    elif client_membership:
        if not task.is_client_visible:
            raise HTTPException(
                status_code=403,
                detail="Task is not visible to client"
            )

        if data.is_internal:
            raise HTTPException(
                status_code=403,
                detail="Clients cannot create internal comments"
            )

    else:
        raise HTTPException(status_code=403, detail="Access denied")

    comment = Comment(
        task_id=task_id,
        user_id=current_user.id,
        content=data.content,
        is_internal=data.is_internal
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment



# Get comments for a task
@app.get("/tasks/{task_id}/comments", response_model=list[CommentResponse])
def get_comments(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    agency_membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    client_membership = db.query(ClientMembership).filter(
        ClientMembership.user_id == current_user.id,
        ClientMembership.client_id == project.client_id
    ).first()

    if agency_membership:
        if agency_membership.role == "agency_member":
            project_membership = db.query(ProjectMember).filter(
                ProjectMember.project_id == project.id,
                ProjectMember.user_id == current_user.id
            ).first()

            if not project_membership:
                raise HTTPException(
                    status_code=403,
                    detail="You are not assigned to this project"
                )

        elif agency_membership.role != "agency_admin":
            raise HTTPException(status_code=403, detail="Access denied")

        comments = db.query(Comment).filter(
            Comment.task_id == task_id
        ).all()

    elif client_membership:
        if not task.is_client_visible:
            raise HTTPException(
                status_code=403,
                detail="Task is not visible to client"
            )

        comments = db.query(Comment).filter(
            Comment.task_id == task_id,
            Comment.is_internal == False
        ).all()

    else:
        raise HTTPException(status_code=403, detail="Access denied")

    return comments




# Create a time entry for a task
@app.post("/tasks/{task_id}/time-entries", response_model=TimeEntryResponse)
def create_time_entry(
    task_id: int,
    data: TimeEntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role == "agency_member":
        project_membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project.id,
            ProjectMember.user_id == current_user.id
        ).first()

        if not project_membership:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this project"
            )

    if data.hours <= 0:
        raise HTTPException(
            status_code=400,
            detail="Hours must be greater than zero"
        )

    entry = TimeEntry(
        task_id=task_id,
        user_id=current_user.id,
        hours=data.hours,
        description=data.description
    )

    db.add(entry)
    db.commit()
    db.refresh(entry)

    return entry



# Get time entries for a project
@app.get("/projects/{project_id}/time-entries")
def get_project_time_entries(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role == "agency_member":
        project_membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        ).first()

        if not project_membership:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this project"
            )

    entries = db.query(TimeEntry).join(Task).filter(
        Task.project_id == project_id
    ).all()

    total_hours = sum(entry.hours for entry in entries)

    return {
        "project_id": project_id,
        "total_hours": total_hours,
        "entries": [
            {
                "id": entry.id,
                "task_id": entry.task_id,
                "user_id": entry.user_id,
                "hours": entry.hours,
                "description": entry.description
            }
            for entry in entries
        ]
    }




# Upload a file for a task
@app.post("/tasks/{task_id}/files")
async def upload_task_file(
    task_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    if not membership:
        raise HTTPException(
            status_code=403,
            detail="Only agency members can upload files"
        )

    if membership.role == "agency_member":
        project_membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project.id,
            ProjectMember.user_id == current_user.id
        ).first()

        if not project_membership:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this project"
            )

    upload_dir = "uploads/task_files"
    os.makedirs(upload_dir, exist_ok=True)

    file_extension = os.path.splitext(file.filename)[1]
    saved_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(upload_dir, saved_filename)

    content = await file.read()

    with open(file_path, "wb") as buffer:
        buffer.write(content)

    task_file = TaskFile(
        task_id=task_id,
        uploaded_by=current_user.id,
        file_name=file.filename,
        file_path=file_path
    )

    db.add(task_file)
    db.commit()
    db.refresh(task_file)

    return {
        "message": "File uploaded successfully",
        "file_id": task_file.id,
        "file_name": task_file.file_name,
        "approval_status": task_file.approval_status
    }




# Get files for a task
@app.get("/tasks/{task_id}/files")
def get_task_files(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    agency_membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    client_membership = db.query(ClientMembership).filter(
        ClientMembership.user_id == current_user.id,
        ClientMembership.client_id == project.client_id
    ).first()

    if agency_membership:
        if agency_membership.role == "agency_member":
            project_membership = db.query(ProjectMember).filter(
                ProjectMember.project_id == project.id,
                ProjectMember.user_id == current_user.id
            ).first()

            if not project_membership:
                raise HTTPException(
                    status_code=403,
                    detail="You are not assigned to this project"
                )

        elif agency_membership.role != "agency_admin":
            raise HTTPException(status_code=403, detail="Access denied")

    elif client_membership:
        if not task.is_client_visible:
            raise HTTPException(
                status_code=403,
                detail="Task is not visible to client"
            )

    else:
        raise HTTPException(status_code=403, detail="Access denied")

    files = db.query(TaskFile).filter(
        TaskFile.task_id == task_id
    ).all()

    return [
        {
            "id": f.id,
            "file_name": f.file_name,
            "approval_status": f.approval_status,
            "review_comments": f.review_comments
        }
        for f in files
    ]



# Review a task file (approve/request changes)
@app.patch("/files/{file_id}/review")
def review_task_file(
    file_id: int,
    data: FileReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task_file = db.query(TaskFile).filter(
        TaskFile.id == file_id
    ).first()

    if not task_file:
        raise HTTPException(status_code=404, detail="File not found")

    task = db.query(Task).filter(
        Task.id == task_file.task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(ClientMembership).filter(
        ClientMembership.user_id == current_user.id,
        ClientMembership.client_id == project.client_id
    ).first()

    if not membership or not task.is_client_visible:
        raise HTTPException(status_code=403, detail="Access denied")

    if data.approval_status not in ["approved", "changes_requested"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid approval status"
        )

    task_file.approval_status = data.approval_status
    task_file.review_comments = data.review_comments

    db.commit()
    db.refresh(task_file)

    return {
        "message": "File review submitted successfully",
        "file_id": task_file.id,
        "approval_status": task_file.approval_status,
        "review_comments": task_file.review_comments
    }



# Project Dashboard API
@app.get("/projects/{project_id}/dashboard")
def project_dashboard(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    if membership.role == "agency_member":
        project_membership = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        ).first()

        if not project_membership:
            raise HTTPException(
                status_code=403,
                detail="You are not assigned to this project"
            )

    tasks = db.query(Task).filter(
        Task.project_id == project_id
    ).all()

    total_hours = db.query(TimeEntry).join(Task).filter(
        Task.project_id == project_id
    ).with_entities(
        func.sum(TimeEntry.hours)
    ).scalar() or 0

    return {
        "project_id": project_id,
        "total_tasks": len(tasks),
        "todo": sum(1 for t in tasks if t.status == "todo"),
        "in_progress": sum(1 for t in tasks if t.status == "in_progress"),
        "done": sum(1 for t in tasks if t.status == "done"),
        "total_hours": total_hours
    }


#Client dashboard API
@app.get("/portal/projects/{project_id}/dashboard")
def client_project_dashboard(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    membership = db.query(ClientMembership).filter(
        ClientMembership.user_id == current_user.id,
        ClientMembership.client_id == project.client_id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    tasks = db.query(Task).filter(
        Task.project_id == project_id,
        Task.is_client_visible == True
    ).all()

    task_ids = [task.id for task in tasks]

    entries = db.query(TimeEntry).filter(
        TimeEntry.task_id.in_(task_ids)
    ).all() if task_ids else []

    return {
        "project_id": project_id,
        "total_tasks": len(tasks),
        "todo": sum(1 for t in tasks if t.status == "todo"),
        "in_progress": sum(1 for t in tasks if t.status == "in_progress"),
        "done": sum(1 for t in tasks if t.status == "done"),
        "total_hours": sum(e.hours for e in entries)
    }

#Remove a user from a project
@app.delete("/projects/{project_id}/members/{user_id}")
def remove_project_member(
    project_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    admin = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id,
        AgencyMembership.role == "agency_admin"
    ).first()

    if not admin:
        raise HTTPException(status_code=403, detail="Only agency admins can remove project members")

    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == user_id
    ).first()

    if not member:
        raise HTTPException(status_code=404, detail="Project member not found")

    db.delete(member)

    db.query(Task).filter(
        Task.project_id == project_id,
        Task.assignee_id == user_id
    ).update(
        {Task.assignee_id: None},
        synchronize_session=False
    )

    db.commit()

    return {"message": "Project member removed successfully. Task assignments cleared; historical records preserved."}


#Send an invitation to a client user
@app.post(
    "/agencies/{agency_id}/invitations",
    response_model=InvitationResponse
)
def create_invitation(
    agency_id: int,
    data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Only agency admins can invite users
    admin = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == agency_id,
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.role == "agency_admin"
    ).first()

    if not admin:
        raise HTTPException(
            status_code=403,
            detail="Only agency admins can send invitations"
        )

    # Validate invitation type
    if data.role not in ["agency_member", "client_user"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid invitation role"
        )

    if data.role == "client_user":
        if not data.client_id:
            raise HTTPException(
                status_code=400,
                detail="Client ID is required for client invitations"
            )

        client = db.query(Client).filter(
            Client.id == data.client_id,
            Client.agency_id == agency_id
        ).first()

        if not client:
            raise HTTPException(
                status_code=404,
                detail="Client not found in this agency"
            )

    elif data.client_id is not None:
        raise HTTPException(
            status_code=400,
            detail="Agency member invitations cannot have a client ID"
        )

    # Reuse an existing pending invitation instead of creating duplicates
    invitation = db.query(Invitation).filter(
        Invitation.email == data.email,
        Invitation.agency_id == agency_id,
        Invitation.client_id == data.client_id,
        Invitation.role == data.role,
        Invitation.status == "pending"
    ).first()

    if invitation:
        invitation.token = secrets.token_urlsafe(32)
        invitation.expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    else:
        invitation = Invitation(
            email=data.email,
            agency_id=agency_id,
            client_id=data.client_id,
            role=data.role,
            token=secrets.token_urlsafe(32),
            status="pending",
            expires_at=datetime.now(timezone.utc) + timedelta(days=7)
        )
        db.add(invitation)

    db.commit()
    db.refresh(invitation)

    return invitation


# Accept an invitation
@app.post("/invitations/accept")
def accept_invitation(
    data: InvitationAccept,
    db: Session = Depends(get_db)
):
    invitation = db.query(Invitation).filter(
        Invitation.token == data.token
    ).with_for_update().first()

    if not invitation:
        raise HTTPException(
            status_code=404,
            detail="Invalid invitation"
        )

    if invitation.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Invitation has already been used"
        )

    if invitation.expires_at < datetime.now(timezone.utc):
        invitation.status = "expired"
        db.commit()
        raise HTTPException(
            status_code=400,
            detail="Invitation has expired"
        )

    # Find existing user or create a new account
    user = db.query(User).filter(
        User.email == invitation.email
    ).first()

    if not user:
        user = User(
            username=data.username,
            email=invitation.email,
            password_hash=hash_password(data.password)
        )
        db.add(user)
        db.flush()

    # Create agency membership
    if invitation.role == "agency_member":
        membership = db.query(AgencyMembership).filter(
            AgencyMembership.user_id == user.id,
            AgencyMembership.agency_id == invitation.agency_id
        ).first()

        if not membership:
            db.add(AgencyMembership(
                user_id=user.id,
                agency_id=invitation.agency_id,
                role="agency_member"
            ))

    # Create client membership
    elif invitation.role == "client_user":
        membership = db.query(ClientMembership).filter(
            ClientMembership.user_id == user.id,
            ClientMembership.client_id == invitation.client_id
        ).first()

        if not membership:
            db.add(ClientMembership(
                user_id=user.id,
                client_id=invitation.client_id
            ))

    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid invitation role"
        )

    # Mark invitation as accepted
    invitation.status = "accepted"

    db.commit()

    return {
        "message": "Invitation accepted successfully",
        "user_id": user.id
    }


#Resend an invitation
@app.post(
    "/agencies/{agency_id}/invitations/{invitation_id}/resend",
    response_model=InvitationResponse
)
def resend_invitation(
    agency_id: int,
    invitation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Only agency admins can resend invitations
    admin = db.query(AgencyMembership).filter(
        AgencyMembership.agency_id == agency_id,
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.role == "agency_admin"
    ).first()

    if not admin:
        raise HTTPException(
            status_code=403,
            detail="Only agency admins can resend invitations"
        )

    invitation = db.query(Invitation).filter(
        Invitation.id == invitation_id,
        Invitation.agency_id == agency_id
    ).first()

    if not invitation:
        raise HTTPException(
            status_code=404,
            detail="Invitation not found"
        )

    if invitation.status == "accepted":
        raise HTTPException(
            status_code=400,
            detail="Accepted invitations cannot be resent"
        )

    # Generate a fresh token and extend expiry
    invitation.token = secrets.token_urlsafe(32)
    invitation.status = "pending"
    invitation.expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    db.commit()
    db.refresh(invitation)

    return invitation

#My Agency API
@app.get("/auth/my-agencies")
def get_my_agencies(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    memberships = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id
    ).all()

    return [
        {
            "agency_id": membership.agency_id,
            "role": membership.role
        }
        for membership in memberships
    ]



# Download a task file
@app.get("/files/{file_id}/download")
def download_task_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task_file = db.query(TaskFile).filter(
        TaskFile.id == file_id
    ).first()

    if not task_file:
        raise HTTPException(status_code=404, detail="File not found")

    task = db.query(Task).filter(
        Task.id == task_file.task_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    project = db.query(Project).filter(
        Project.id == task.project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    agency_membership = db.query(AgencyMembership).filter(
        AgencyMembership.user_id == current_user.id,
        AgencyMembership.agency_id == project.agency_id
    ).first()

    client_membership = db.query(ClientMembership).filter(
        ClientMembership.user_id == current_user.id,
        ClientMembership.client_id == project.client_id
    ).first()

    if agency_membership:
        if agency_membership.role == "agency_member":
            project_membership = db.query(ProjectMember).filter(
                ProjectMember.project_id == project.id,
                ProjectMember.user_id == current_user.id
            ).first()

            if not project_membership:
                raise HTTPException(
                    status_code=403,
                    detail="You are not assigned to this project"
                )

        elif agency_membership.role != "agency_admin":
            raise HTTPException(status_code=403, detail="Access denied")

    elif client_membership:
        if not task.is_client_visible:
            raise HTTPException(
                status_code=403,
                detail="Task is not visible to client"
            )

    else:
        raise HTTPException(status_code=403, detail="Access denied")

    if not os.path.isfile(task_file.file_path):
        raise HTTPException(status_code=404, detail="File not found on server")

    return FileResponse(
        path=task_file.file_path,
        filename=task_file.file_name,
        media_type="application/octet-stream"
    )

