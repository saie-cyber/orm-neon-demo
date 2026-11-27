from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db,engine
from models import Base, Note
from schemas import NoteCreate, NoteUpdate, NoteResponse
from sqlalchemy import select

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "ORM with Neon is working"}

@app.get("/notes")
def list_notes(db: Session = Depends(get_db)):
    statement = select(Note)
    notes = db.scalars(statement).all()
    return notes

@app.get("/notes/{note_id}")
def read_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return {
        "id": note.id, "title": note.title
    }

@app.post("/notes",status_code=status.HTTP_201_CREATED)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    new_note = Note(title=note.title)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return {
        "id": new_note.id, "title": new_note.title
    }

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
    return {"message": "Note deleted successfully"}

@app.put("/notes/{note_id}", response_model=NoteResponse)
def update_note(note_id: int, note: NoteUpdate, db: Session = Depends(get_db)):
    existing_note = db.get(Note, note_id)
    if existing_note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    existing_note.title = note.title
    db.commit()
    db.refresh(existing_note)
    return existing_note