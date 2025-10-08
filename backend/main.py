import uuid
import logging
from fastapi import FastAPI, WebSocket, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from multiprocessing import Process # Import the Process class

from .database import models
from .database.connection import SessionLocal, create_db_and_tables
from .workflows.worker import run_crew_task # Import our new worker function

# --- Application Setup & Events ---
app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- CORS Configuration ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Dependency for Database Session ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Pydantic Models ---
class AutomateRequest(BaseModel):
    objective: str
    output_format: str = "summary"

class AutomateResponse(BaseModel):
    task_id: str
    status: str

# --- API Endpoints ---
@app.get("/api/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/automate", response_model=AutomateResponse)
async def start_automation(
    request: AutomateRequest,
    db: Session = Depends(get_db)
):
    task_id = uuid.uuid4()
    new_task = models.Task(
        id=task_id,
        objective=request.objective,
        output_format=request.output_format,
        status="pending"
    )
    db.add(new_task)
    db.commit()

    # Create and start the new process
    process = Process(
        target=run_crew_task,
        args=(str(task_id), request.objective, request.output_format)
    )
    process.start()

    logging.info(f"Started background process {process.pid} for task {task_id}")

    return {"task_id": str(task_id), "status": "pending"}

@app.get("/api/status/{task_id}")
def get_status(task_id: str, db: Session = Depends(get_db)):
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        return {"status": "not_found", "message": "Invalid Task ID format."}

    task = db.query(models.Task).filter(models.Task.id == task_uuid).first()

    if not task:
        return {"status": "not_found"}
    return {"task_id": str(task.id), "status": task.status, "result": task.result}




# WebSocket endpoint remains the same for now
@app.websocket("/ws/automation/{task_id}")
async def websocket_endpoint(websocket: WebSocket, task_id: str):
    # ... (no changes here yet)
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Message text was: {data}")
    except Exception as e:
        logging.info(f"WebSocket connection closed for task {task_id}: {e}")