from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base

# The URL for our database file.
# "sqlite:///./autoweb.db" means a file named 'autoweb.db' in the project root.
SQLALCHEMY_DATABASE_URL = "sqlite:///./autoweb.db"

# The SQLAlchemy engine is the main entry point to the database.
# The 'connect_args' is required for using SQLite with FastAPI's multi-threaded nature.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# A SessionLocal class is a "factory" for creating new database sessions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_db_and_tables():
    """
    This function will be called on application startup to create the
    database file and all the tables defined in models.py.
    """
    Base.metadata.create_all(bind=engine)