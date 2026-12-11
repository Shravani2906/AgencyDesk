
from datetime import date, timedelta, datetime, timezone
from database import SessionLocal
from models import (
    Agency, User, AgencyMembership, Client, ClientMembership,
    Project, ProjectMember, Task, Comment, TimeEntry
)
from auth import hash_password


DEMO_PASSWORD = "AgencyDesk@1234"


def get_or_create(db, model, filters, defaults=None):
    record = db.query(model).filter_by(**filters).first()

    if record:
        return record

    values = {**filters, **(defaults or {})}
    record = model(**values)
    db.add(record)
    db.flush()
    return record


def get_user(db, username, email):
    return get_or_create(
        db,
        User,
        {"email": email},
        {
            "username": username,
            "password_hash": hash_password(DEMO_PASSWORD)
        }
    )


def seed():
    db = SessionLocal()

    try:
        # ---------- Agency 1 ----------
        agency1 = get_or_create(
            db, Agency, {"name": "Techno Solutions"}
        )

        admin1 = get_user(db, "techno_admin", "techno_admin@demo.com")
        member1 = get_user(db, "techno_member", "techno_member@demo.com")
        client_user1 = get_user(db, "techno_client", "techno_client@demo.com")

        get_or_create(
            db, AgencyMembership,
            {"agency_id": agency1.id, "user_id": admin1.id},
            {"role": "agency_admin"}
        )
        get_or_create(
            db, AgencyMembership,
            {"agency_id": agency1.id, "user_id": member1.id},
            {"role": "agency_member"}
        )

        client1 = get_or_create(
            db, Client,
            {"agency_id": agency1.id, "name": "HydroTech Corporation"}
        )

        get_or_create(
            db, ClientMembership,
            {"client_id": client1.id, "user_id": client_user1.id}
        )

        project1 = get_or_create(
            db, Project,
            {"agency_id": agency1.id, "client_id": client1.id,
             "name": "Website Redesign"},
            {"description": "Redesign and development of the company website."}
        )

        get_or_create(
            db, ProjectMember,
            {"project_id": project1.id, "user_id": member1.id}
        )

        task1 = get_or_create(
            db, Task,
            {"project_id": project1.id, "title": "Create homepage design"},
            {
                "description": "Prepare the new homepage layout.",
                "status": "in_progress",
                "priority": "high",
                "assignee_id": member1.id,
                "due_date": date.today() + timedelta(days=7),
                "is_client_visible": True
            }
        )

        task2 = get_or_create(
            db, Task,
            {"project_id": project1.id, "title": "Review internal requirements"},
            {
                "description": "Review project requirements with the team.",
                "status": "todo",
                "priority": "medium",
                "assignee_id": member1.id,
                "due_date": date.today() + timedelta(days=10),
                "is_client_visible": False
            }
        )

        get_or_create(
            db, Comment,
            {"task_id": task1.id, "user_id": member1.id,
             "content": "The initial homepage design is ready for review."}
        )

        get_or_create(
            db, Comment,
            {"task_id": task2.id, "user_id": admin1.id,
             "content": "Discuss the internal requirements with the team.",
             "is_internal": True}
        )

        get_or_create(
            db, TimeEntry,
            {"task_id": task1.id, "user_id": member1.id,
             "description": "Worked on homepage wireframes."},
            {"hours": 2.5}
        )

        # ---------- Agency 2 ----------
        agency2 = get_or_create(
            db, Agency, {"name": "Creative Works"}
        )

        admin2 = get_user(db, "creative_admin", "creative_admin@demo.com")
        member2 = get_user(db, "creative_member", "creative_member@demo.com")
        client_user2 = get_user(db, "creative_client", "creative_client@demo.com")

        get_or_create(
            db, AgencyMembership,
            {"agency_id": agency2.id, "user_id": admin2.id},
            {"role": "agency_admin"}
        )
        get_or_create(
            db, AgencyMembership,
            {"agency_id": agency2.id, "user_id": member2.id},
            {"role": "agency_member"}
        )

        client2 = get_or_create(
            db, Client,
            {"agency_id": agency2.id, "name": "Derma Solutions"}
        )

        get_or_create(
            db, ClientMembership,
            {"client_id": client2.id, "user_id": client_user2.id}
        )

        project2 = get_or_create(
            db, Project,
            {"agency_id": agency2.id, "client_id": client2.id,
             "name": "E-commerce Platform"},
            {"description": "Development of an online shopping platform."}
        )

        get_or_create(
            db, ProjectMember,
            {"project_id": project2.id, "user_id": member2.id}
        )

        get_or_create(
            db, Task,
            {"project_id": project2.id, "title": "Build product listing page"},
            {
                "description": "Create the product listing interface.",
                "status": "todo",
                "priority": "high",
                "assignee_id": member2.id,
                "due_date": date.today() + timedelta(days=8),
                "is_client_visible": True
            }
        )

        get_or_create(
            db, Task,
            {"project_id": project2.id, "title": "Configure deployment"},
            {
                "description": "Prepare internal deployment configuration.",
                "status": "todo",
                "priority": "medium",
                "assignee_id": member2.id,
                "due_date": date.today() + timedelta(days=12),
                "is_client_visible": False
            }
        )

        db.commit()
        print("Seed data created successfully!")
        print("Demo password for all seed accounts:", DEMO_PASSWORD)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed()
