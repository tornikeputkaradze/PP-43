# გაშვება: alembic upgrade head  →  uvicorn main:app --reload
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Book
from schemas import BookCreate, BookParams, BookResponse, BookUpdate

app = FastAPI()


def get_book_or_404(book_id: int, db: Session = Depends(get_db)):
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="წიგნი ვერ მოიძებნა")
    return book


@app.post("/books", response_model=BookResponse, status_code=201)
def create_book(book_in: BookCreate, db: Session = Depends(get_db)):
    book = Book(**book_in.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@app.get("/books", response_model=list[BookResponse])
def get_books(params: BookParams = Query(), db: Session = Depends(get_db)):
    query = select(Book)
    if params.price_from is not None:
        query = query.where(Book.price >= params.price_from)
    if params.price_to is not None:
        query = query.where(Book.price <= params.price_to)
    skip = (params.page - 1) * params.size
    return db.execute(
        query.order_by(Book.id).offset(skip).limit(params.size)
    ).scalars().all()


@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book: Book = Depends(get_book_or_404)):
    return book


@app.put("/books/{book_id}", response_model=BookResponse)
def replace_book(
    book_in: BookCreate,
    book: Book = Depends(get_book_or_404),
    db: Session = Depends(get_db),
):
    for field, value in book_in.model_dump().items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


@app.patch("/books/{book_id}", response_model=BookResponse)
def update_book(
    book_in: BookUpdate,
    book: Book = Depends(get_book_or_404),
    db: Session = Depends(get_db),
):
    for field, value in book_in.model_dump(exclude_none=True).items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book: Book = Depends(get_book_or_404), db: Session = Depends(get_db)):
    db.delete(book)
    db.commit()
