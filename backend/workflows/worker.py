import uuid
import logging
from backend.database.connection import SessionLocal
from backend.database import models
from backend.workflows.crew import AutomationCrew

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_crew_task(task_id_str: str, objective: str, output_format: str):
    """
    The main function executed by the worker process.
    It runs the full AutomationCrew and updates the database.
    """
    task_id = uuid.UUID(task_id_str)
    db = SessionLocal()
    try:
        # 1. Find the task and update its status to "running"
        task = db.query(models.Task).filter(models.Task.id == task_id).first()
        if not task:
            logging.error(f"Worker: Task {task_id} not found.")
            return

        task.status = "running"
        db.commit()
        logging.info(f"Worker Task {task_id}: Status set to running.")

        # 2. Run the synchronous crew code
        automation_crew = AutomationCrew(objective, output_format)
        result = automation_crew.run()

        # 3. Update task with final result
        task.status = "completed"
        task.result = str(result)
        logging.info(f"Worker Task {task_id}: Automation completed successfully.")

    except Exception as e:
        logging.error(f"Worker Task {task_id}: An error occurred: {e}", exc_info=True)
        # If an error occurs, update the task status to "failed"
        if 'task' in locals() and task:
            task.status = "failed"
            task.result = str(e)
    finally:
        # 4. Commit final changes and close the session
        if 'task' in locals() and task:
            db.commit()
        db.close()
        logging.info(f"Worker Task {task_id}: Database session closed.")