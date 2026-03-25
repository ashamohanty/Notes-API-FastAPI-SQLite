from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import SessionLocal, engine, Base
import models

app = FastAPI()

Base.metadata.create_all(bind=engine)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class NoteCreate(BaseModel):
    text: str

@app.get("/")
def home():
    return {"message": "API is working"}

@app.post("/notes")
def add_note(note: NoteCreate, db: Session = Depends(get_db)):
    new_note = models.Note(text=note.text)
    db.add(new_note)
    db.commit()
    return {"message": "Note saved in DB"}

@app.get("/notes")
def get_notes(db: Session = Depends(get_db)):
    return db.query(models.Note).all()

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(models.Note).filter(models.Note.id == note_id).first()
    
    if not note:
        return {"error": "Note not found"}
    
    db.delete(note)
    db.commit()
    
    return {"message": "Note deleted"}

@app.put("/notes/{note_id}")
def update_note(note_id: int, updated_note: NoteCreate, db: Session = Depends(get_db)):
    note = db.query(models.Note).filter(models.Note.id == note_id).first()
    
    if not note:
        return {"error": "Note not found"}
    
    note.text = updated_note.text
    db.commit()
    
    return {"message": "Note updated"}