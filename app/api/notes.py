from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.note import Note
from app.services.auth_service import get_user_by_email
from app.core.auth_identity import get_current_email_from_request
from app.schemas.note import NoteCreate, NoteUpdate, NoteOut

router = APIRouter(prefix="/notes", tags=["notes"])

def get_current_user_id(request: Request, db: Session) -> int:
    email = get_current_email_from_request(request)
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user.id

@router.post("/", response_model=NoteOut)
def create_note(payload: NoteCreate, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    note = Note(user_id=user_id, title=payload.title, content=payload.content or "")
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

@router.get("/", response_model=list[NoteOut])
def list_my_notes(request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    return db.query(Note).filter(Note.user_id == user_id).order_by(Note.id.desc()).all()

@router.put("/{note_id}", response_model=NoteOut)
def update_note(note_id: int, payload: NoteUpdate, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    if note.user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    if payload.title is not None:
        note.title = payload.title
    if payload.content is not None:
        note.content = payload.content

    db.commit()
    db.refresh(note)
    return note

@router.delete("/{note_id}")
def delete_note(note_id: int, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request, db)
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    if note.user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    db.delete(note)
    db.commit()
    return {"message": "Note deleted"}