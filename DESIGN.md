# AgencyDesk – Design Decisions

## 1. Tenant Isolation

AgencyDesk uses a multi-tenant architecture. Each agency has its own clients, projects, tasks and memberships. The `agency_id` field associates clients and projects with their agency. Agency membership is stored separately in `agency_memberships`, allowing users to have different roles in different agencies.

Every protected agency API verifies the authenticated user's agency membership before allowing access. Project-level operations also validate project membership for agency members. Agency admins can access all projects within their agency, while agency members can access only their assigned projects.

These checks prevent users from accessing another agency's data by guessing resource IDs.

## 2. Internal Content Protection

Tasks contain an `is_client_visible` flag. Client portal APIs return only tasks marked as client-visible. Internal comments are excluded from client responses, and clients cannot create internal comments.

File visibility inherits the visibility of its parent task. Clients can access and review files only when the associated task is client-visible and belongs to a client they are associated with.

Clients can add comments and review files but cannot create tasks, change task status or log working hours.

## 3. Identity Across Agencies

Users have a global identity through a unique email address. Agency roles are stored in `agency_memberships`, while client portal access is stored in `client_memberships`.

This allows the same user to work with multiple agencies or clients without creating duplicate accounts. Their access is determined by their memberships for the requested resource.

## 4. Team Member Removal

When an agency member is removed from a project, their project membership is deleted and their task assignments are cleared by setting `assignee_id` to `NULL`.

Historical comments and time entries remain available for audit purposes. This preserves project history without allowing the removed member to retain project access.

## 5. Edge Cases

**A client contact working with multiple agencies:** The same email address can be associated with multiple client memberships. Access is checked against the specific client's membership for each project, preventing access to another client's information.

**A removed project member:** If an agency member is removed from a project, their previous comments and time entries remain stored, but they can no longer access that project through project-level APIs.