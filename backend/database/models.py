import uuid
from sqlalchemy import create_engine, Column, String, Text, DateTime, func
from sqlalchemy.orm import declarative_base
from sqlalchemy.dialects.postgresql import UUID

# Base class for our ORM models
Base = declarative_base()

class Task(Base):
    """
    SQLAlchemy model for the tasks table.
    This table will store the record of each automation job.
    """
    __tablename__ = "tasks"

    # A universally unique identifier for each task
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # The user's objective for the task
    objective = Column(String, nullable=False)

    # The requested format for the final output (e.g., 'summary', 'json')
    output_format = Column(String, default="summary")

    # The current status of the task ('pending', 'running', 'completed', 'failed')
    status = Column(String, default="pending")

    # The final result of the automation, stored as a string (can be JSON, Markdown, etc.)
    result = Column(Text, nullable=True)

    # Timestamps for tracking
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())