
from sqlalchemy import text
from database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        print("Connected to PostgreSQL successfully!")
        print(result.scalar())

except Exception as e:
    print("Database connection failed:", e)
