
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from database import SessionLocal
from models import Agency, Project, Task


BASE_URL = "http://127.0.0.1:8001"
DEMO_PASSWORD = "AgencyDesk@1234"

passed = 0
failed = 0


def api_request(method, path, token=None, payload=None):
    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    data = json.dumps(payload).encode() if payload is not None else None

    request = Request(
        BASE_URL + path,
        data=data,
        headers=headers,
        method=method
    )

    try:
        with urlopen(request) as response:
            body = response.read().decode()
            return response.status, json.loads(body) if body else None

    except HTTPError as error:
        body = error.read().decode()
        try:
            body = json.loads(body)
        except json.JSONDecodeError:
            pass

        return error.code, body


def login(email):
    status, data = api_request(
        "POST",
        "/auth/login",
        payload={
            "email": email,
            "password": DEMO_PASSWORD
        }
    )

    if status != 200:
        raise Exception(f"Login failed for {email}: {data}")

    return data["access_token"]


def check(description, condition):
    global passed, failed

    if condition:
        passed += 1
        print(f"PASS: {description}")
    else:
        failed += 1
        print(f"FAIL: {description}")


def main():
    db = SessionLocal()

    try:
        agency1 = db.query(Agency).filter(
            Agency.name == "Techno Solutions"
        ).first()

        agency2 = db.query(Agency).filter(
            Agency.name == "Creative Works"
        ).first()

        if not agency1 or not agency2:
            raise Exception("Demo agencies not found. Run seed.py first.")

        project1 = db.query(Project).filter(
            Project.agency_id == agency1.id
        ).first()

        project2 = db.query(Project).filter(
            Project.agency_id == agency2.id
        ).first()

        if not project1 or not project2:
            raise Exception("Demo projects not found. Run seed.py first.")

        visible_task = db.query(Task).filter(
            Task.project_id == project1.id,
            Task.is_client_visible == True
        ).first()

        internal_task = db.query(Task).filter(
            Task.project_id == project1.id,
            Task.is_client_visible == False
        ).first()

        if not visible_task or not internal_task:
            raise Exception("Visible/internal demo tasks not found.")

        print("\nLogging in demo users...")

        admin_token = login("techno_admin@demo.com")
        member_token = login("techno_member@demo.com")
        client_token = login("techno_client@demo.com")

        print("\n--- Tenant Isolation Tests ---")

        status, _ = api_request(
            "GET",
            f"/agencies/{agency2.id}/projects",
            admin_token
        )
        check("Agency 1 admin cannot access Agency 2 projects", status == 403)

        status, _ = api_request(
            "GET",
            f"/projects/{project2.id}/tasks",
            admin_token
        )
        check("Agency 1 admin cannot access Agency 2 tasks", status == 403)

        print("\n--- Agency Member Tests ---")

        status, data = api_request(
            "GET",
            f"/agencies/{agency1.id}/projects",
            member_token
        )

        check("Agency member can list assigned projects", status == 200)

        if status == 200:
            project_ids = [p["id"] for p in data]
            check(
                "Agency member sees their assigned project",
                project1.id in project_ids
            )

        status, _ = api_request(
            "GET",
            f"/projects/{project2.id}/tasks",
            member_token
        )
        check("Agency member cannot access another agency's project", status == 403)

        print("\n--- Client Visibility Tests ---")

        status, data = api_request(
            "GET",
            "/portal/projects",
            client_token
        )

        check("Client can list their own projects", status == 200)

        if status == 200:
            project_ids = [p["id"] for p in data]
            check("Client sees their own project", project1.id in project_ids)
            check("Client cannot see another agency's project", project2.id not in project_ids)

        status, data = api_request(
            "GET",
            f"/portal/projects/{project1.id}/tasks",
            client_token
        )

        check("Client can access their project tasks", status == 200)

        if status == 200:
            task_ids = [t["id"] for t in data]
            check("Client can see client-visible task", visible_task.id in task_ids)
            check("Client cannot see internal task", internal_task.id not in task_ids)

        status, _ = api_request(
            "GET",
            f"/tasks/{internal_task.id}/comments",
            client_token
        )
        check("Client cannot access comments on internal task", status == 403)

        status, data = api_request(
            "GET",
            f"/tasks/{visible_task.id}/comments",
            client_token
        )

        check("Client can access comments on visible task", status == 200)

        if status == 200:
            check(
                "Client cannot see internal comments",
                all(not comment["is_internal"] for comment in data)
            )

    finally:
        db.close()

    print("\n--- Security Test Summary ---")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")

    if failed:
        print("\nSome tests failed. Review the endpoint permissions.")
    else:
        print("\nAll security tests passed!")


if __name__ == "__main__":
    main()
