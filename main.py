from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

import models
import schemas
import crud
from database import engine, get_db


# Create database tables
models.Base.metadata.create_all(bind=engine)


# Base directory path
BASE_DIR = Path(__file__).resolve().parent


# Create FastAPI app
app = FastAPI(
    title="Book Library API",
    description="A RESTful API and Web Application for managing book collections",
    version="1.0.0"
)


# Static files and templates setup
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


# =====================================================
# Web Page Routes
# =====================================================

@app.get("/")
def home_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.get("/books-page")
def books_page(request: Request, db: Session = Depends(get_db)):
    books = crud.get_all_books(db)

    return templates.TemplateResponse(
        request=request,
        name="books.html",
        context={
            "books": books
        }
    )


@app.get("/add-book-page")
def add_book_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="add_book.html",
        context={}
    )


@app.post("/add-book-form")
def add_book_form(
    title: str = Form(...),
    author: str = Form(...),
    category: str = Form(...),
    publication_year: int = Form(...),
    price: float = Form(...),
    description: str = Form(...),
    db: Session = Depends(get_db)
):
    book_data = schemas.BookCreate(
        title=title,
        author=author,
        category=category,
        publication_year=publication_year,
        price=price,
        description=description
    )

    crud.create_book(db, book_data)

    return RedirectResponse(
        url="/books-page",
        status_code=303
    )


@app.get("/delete-book/{book_id}")
def delete_book_from_page(book_id: int, db: Session = Depends(get_db)):
    deleted_book = crud.delete_book(db, book_id)

    if deleted_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return RedirectResponse(
        url="/books-page",
        status_code=303
    )


# =====================================================
# RESTful API Routes
# =====================================================

@app.get("/api/books", response_model=list[schemas.BookResponse])
def api_get_books(db: Session = Depends(get_db)):
    return crud.get_all_books(db)


@app.get("/api/books/{book_id}", response_model=schemas.BookResponse)
def api_get_book(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book_by_id(db, book_id)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@app.post("/api/books", response_model=schemas.BookResponse)
def api_create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    return crud.create_book(db, book)


@app.put("/api/books/{book_id}", response_model=schemas.BookResponse)
def api_update_book(
    book_id: int,
    book: schemas.BookUpdate,
    db: Session = Depends(get_db)
):
    updated_book = crud.update_book(db, book_id, book)

    if updated_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return updated_book


@app.delete("/api/books/{book_id}")
def api_delete_book(book_id: int, db: Session = Depends(get_db)):
    deleted_book = crud.delete_book(db, book_id)

    if deleted_book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return {
        "message": "Book deleted successfully",
        "deleted_book": deleted_book.title
    }