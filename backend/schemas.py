from pydantic import BaseModel
from datetime import date
from typing import Optional

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    agency_name: str

class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class ClientCreate(BaseModel):
    name: str

class ProjectCreate(BaseModel):
    client_id: int
    name: str
    description: str | None = None
    
class ProjectResponse(BaseModel):
    id: int
    client_id: int
    name: str
    description: str | None = None
    status: str

    class Config:
        from_attributes = True

class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    priority: str | None = None
    assignee_id: int | None = None
    due_date: date | None = None
    is_client_visible: bool | None = None

class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None
    assignee_id: int | None = None
    due_date: date | None = None
    is_client_visible: bool | None = None

class TaskResponse(BaseModel):
    id: int
    project_id: int
    title: str
    description: str | None = None
    status: str
    priority: str
    assignee_id: int | None = None
    due_date: date | None = None
    is_client_visible: bool | None = None

    class Config:
        from_attributes = True

class ClientUserCreate(BaseModel):
    username: str
    email: str
    password: str

class CommentCreate(BaseModel):
    content: str
    is_internal: bool

class CommentResponse(BaseModel):
    id: int
    task_id: int
    user_id: int
    content: str
    is_internal: bool

    class Config:
        from_attributes = True 

class TimeEntryCreate(BaseModel):
    hours: float
    description: str | None = None

class TimeEntryResponse(BaseModel):
    id: int
    task_id: int
    user_id: int
    hours: float
    description: str | None = None

    class Config:
        from_attributes = True

class FileReview(BaseModel):
    approval_status: str
    review_comments: str | None = None

    class Config:
        from_attributes = True

class InvitationCreate(BaseModel):
    email: str
    role: str
    client_id: Optional[int] | None = None

class InvitationResponse(BaseModel):
    id: int
    email: str
    agency_id: int
    client_id: Optional[int] | None = None
    role: str
    status: str
    token: str

    class Config:
        from_attributes = True

class InvitationAccept(BaseModel):
    token: str
    username: str
    password: str