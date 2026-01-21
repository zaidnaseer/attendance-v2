# app/main.py

from fastapi import FastAPI, UploadFile, Depends, HTTPException
from sqlalchemy.orm import Session
from PIL import Image
import numpy as np
import pickle

from .database import SessionLocal, engine
from .models import Base, User, Attendance
from .face_engine import get_embedding
from .crud import find_match

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ArcFace Attendance System")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/register")
async def register_user(
    name: str,
    file: UploadFile,
    db: Session = Depends(get_db)
):
    img = Image.open(file.file).convert("RGB")
    img_np = np.array(img)

    embedding = get_embedding(img_np)
    if embedding is None:
        raise HTTPException(400, "Exactly one face required")

    user = User(
        name=name,
        embedding=pickle.dumps(embedding)
    )
    db.add(user)
    db.commit()

    return {"status": "registered", "name": name}


@app.post("/attendance")
async def mark_attendance(
    file: UploadFile,
    db: Session = Depends(get_db)
):
    img = Image.open(file.file).convert("RGB")
    img_np = np.array(img)

    embedding = get_embedding(img_np)
    if embedding is None:
        raise HTTPException(400, "Face not detected")

    user_id = find_match(db, embedding)
    if not user_id:
        return {"status": "no match"}

    record = Attendance(user_id=user_id)
    db.add(record)
    db.commit()

    return {"status": "present", "user_id": user_id}