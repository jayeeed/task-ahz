from pydantic import BaseModel
from datetime import date
from typing import List, Optional


class AuthorBase(BaseModel):
    name: str
    date_of_birth: date


class AuthorCreate(AuthorBase):
    pass


class Author(AuthorBase):
    id: int

    class Config:
        from_attributes = True


class BookBase(BaseModel):
    title: str
    author_id: int
    published_date: date
    genre: str
    is_archived: bool = False


class BookCreate(BookBase):
    pass


class Book(BookBase):
    id: int

    class Config:
        from_attributes = True


class BookResponse(Book):
    author: Author

    class Config:
        from_attributes = True


class AuthorResponse(Author):
    books: List[Book] = []

    class Config:
        from_attributes = True
