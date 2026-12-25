# გაშვება: python init_db.py  →  uvicorn main:app --reload
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Student
from schemas import StudentCreate, StudentResponse

app = FastAPI()


@app.post("/students", response_model=StudentResponse, status_code=201)
def create_student(student_in: StudentCreate, db: Session = Depends(get_db)):
    existing = db.scalars(select(Student).where(Student.email == student_in.email)).first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="ამ email-ით სტუდენტი უკვე არსებობს")
    student = Student(**student_in.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@app.get("/students", response_model=list[StudentResponse])
def get_students(db: Session = Depends(get_db)):
    return db.scalars(select(Student).order_by(Student.id)).all()


@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="სტუდენტი ვერ მოიძებნა")
    return student
