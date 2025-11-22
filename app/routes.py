from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from . import models, schemas
from .models import SessionLocal

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/authors/", response_model=schemas.Author)
def create_author(author: schemas.AuthorCreate, db: Session = Depends(get_db)):
    db_author = models.Author(**author.model_dump())
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    return db_author


@router.get("/authors/", response_model=List[schemas.AuthorResponse])
def read_authors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    authors = (
        db.query(models.Author)
        .options(joinedload(models.Author.books))
        .offset(skip)
        .limit(limit)
        .all()
    )
    return authors


@router.get("/authors/{author_id}", response_model=schemas.AuthorResponse)
def read_author(author_id: int, db: Session = Depends(get_db)):
    db_author = (
        db.query(models.Author)
        .options(joinedload(models.Author.books))
        .filter(models.Author.id == author_id)
        .first()
    )
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return db_author


@router.put("/authors/{author_id}", response_model=schemas.Author)
def update_author(
    author_id: int, author: schemas.AuthorCreate, db: Session = Depends(get_db)
):
    db_author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")

    for key, value in author.model_dump().items():
        setattr(db_author, key, value)

    db.commit()
    db.refresh(db_author)
    return db_author


@router.patch("/authors/{author_id}", response_model=schemas.Author)
def patch_author(
    author_id: int, author: schemas.AuthorCreate, db: Session = Depends(get_db)
):
    db_author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")

    for key, value in author.model_dump().items():
        if value is not None:
            setattr(db_author, key, value)

    db.commit()
    db.refresh(db_author)
    return db_author


@router.delete("/authors/{author_id}")
def delete_author(author_id: int, db: Session = Depends(get_db)):
    db_author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")

    db.delete(db_author)
    db.commit()
    return {"message": "Author deleted successfully"}


@router.post("/books/", response_model=schemas.Book)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    db_book = models.Book(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


@router.get("/books/", response_model=List[schemas.BookResponse])
def read_books(
    skip: int = 0,
    limit: int = 100,
    author_name: Optional[str] = Query(None, description="Filter books by author name"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Book).options(joinedload(models.Book.author))

    if author_name:
        query = query.join(models.Author).filter(
            models.Author.name.contains(author_name)
        )

    books = query.offset(skip).limit(limit).all()
    return books


@router.get("/books/search", response_model=List[schemas.BookResponse])
def search_books_by_author(
    author_name: str = Query(..., description="Search books by author name"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """
    Search books by author name using query parameter.
    """
    books = (
        db.query(models.Book)
        .join(models.Author)
        .filter(models.Author.name == author_name)
        .options(joinedload(models.Book.author))
        .offset(skip)
        .limit(limit)
        .all()
    )
    return books


@router.get("/books/{book_id}", response_model=schemas.BookResponse)
def read_book(book_id: int, db: Session = Depends(get_db)):
    db_book = (
        db.query(models.Book)
        .options(joinedload(models.Book.author))
        .filter(models.Book.id == book_id)
        .first()
    )
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book


@router.put("/books/{book_id}", response_model=schemas.Book)
def update_book(book_id: int, book: schemas.BookCreate, db: Session = Depends(get_db)):
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    for key, value in book.model_dump().items():
        setattr(db_book, key, value)

    db.commit()
    db.refresh(db_book)
    return db_book


@router.patch("/books/{book_id}", response_model=schemas.Book)
def patch_book(book_id: int, book: schemas.BookCreate, db: Session = Depends(get_db)):
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    for key, value in book.model_dump().items():
        if value is not None:
            setattr(db_book, key, value)

    db.commit()
    db.refresh(db_book)
    return db_book


@router.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    db.delete(db_book)
    db.commit()
    return {"message": "Book deleted successfully"}
