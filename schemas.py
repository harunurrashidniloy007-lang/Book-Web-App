from pydantic import BaseModel


class BookBase(BaseModel):
    title: str
    author: str
    category: str
    publication_year: int
    price: float
    description: str | None = None


class BookCreate(BookBase):
    pass


class BookUpdate(BookBase):
    pass


class BookResponse(BookBase):
    id: int

    class Config:
        from_attributes = True