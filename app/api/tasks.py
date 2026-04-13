from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.auth_identity import get_current_email_from_request
from app.db.session import get_db
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.services.auth_service import get_user_by_email

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_current_user_id(request: Request, db: Session) -> int:
    email = get_current_email_from_request(request)

    db_user = get_user_by_email(db, email)
    if not db_user:
        raise HTTPException(status_code=401, detail="User not found")
    return db_user.id


@router.post("/", response_model=TaskOut)
def create_task(payload: TaskCreate, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    task = Task(user_id=user_id, title=payload.title, status=payload.status or "todo")
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/", response_model=list[TaskOut])
def list_my_tasks(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    return db.query(Task).filter(Task.user_id == user_id).order_by(Task.id.desc()).all()


@router.put("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    if payload.title is not None:
        task.title = payload.title
    if payload.status is not None:
        task.status = payload.status

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}")
def delete_task(task_id: int, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted"}