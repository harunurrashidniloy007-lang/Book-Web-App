from sqlalchemy.orm import Session
import models
import schemas


def get_all_books(db: Session):
    return db.query(models.Book).all()


def get_book_by_id(db: Session, book_id: int):
    return db.query(models.Book).filter(models.Book.id == book_id).first()


def create_book(db: Session, book: schemas.BookCreate):
    new_book = models.Book(
        title=book.title,
        author=book.author,
        category=book.category,
        publication_year=book.publication_year,
        price=book.price,
        description=book.description
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book


def update_book(db: Session, book_id: int, book: schemas.BookUpdate):
    existing_book = get_book_by_id(db, book_id)

    if existing_book is None:
        return None

    existing_book.title = book.title
    existing_book.author = book.author
    existing_book.category = book.category
    existing_book.publication_year = book.publication_year
    existing_book.price = book.price
    existing_book.description = book.description

    db.commit()
    db.refresh(existing_book)

    return existing_book


def delete_book(db: Session, book_id: int):
    existing_book = get_book_by_id(db, book_id)

    if existing_book is None:
        return None

    db.delete(existing_book)
    db.commit()

    return existing_book