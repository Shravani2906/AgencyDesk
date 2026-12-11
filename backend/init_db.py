
from database import engine, Base
from models import Agency, User, AgencyMembership

Base.metadata.create_all(bind=engine)

print("AgencyDesk tables created successfully!")
