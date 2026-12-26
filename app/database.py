
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

import os
from pathlib import Path

# SQLite file in the project root, whatever folder the server starts from
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{Path(__file__).resolve().parent.parent / 'leadflow.db'}"
)

# Create the database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for our database models
Base = declarative_base()


# Function to provide a database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
