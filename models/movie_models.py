from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

class Location(str, Enum):
    MSK = "MSK"
    SPB = "SPB"


class CreateMovieRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    imageUrl: str
    price: int = Field(..., ge=1)
    description: str = Field(..., min_length=3)
    location: Location
    published: bool = True
    genreId: int



class Genre(BaseModel):
    name: str


class MovieReviewResponse(BaseModel):
    userId: str
    rating: float
    text: str
    createdAt: datetime
    user: dict


class MovieResponse(BaseModel):
    id: int
    name: str
    price: int
    description: str
    imageUrl: str
    location: Location
    published: bool
    rating: float = Field(..., ge=0, le=5)
    genreId: int
    createdAt: datetime
    genre: Genre

class FindOneMovieResponse(MovieResponse):
    reviews: list[MovieReviewResponse]


class MovieListItem(BaseModel):
    id: int
    name: str
    description: str
    genreId: int
    imageUrl: str
    price: int
    rating: float = Field(..., ge=0, le=5)
    location: Location
    published: bool
    createdAt: datetime
    genre: Genre


class MoviesPageResponse(BaseModel):
    movies: list[MovieListItem]
    count: int
    page: int
    pageSize: int
    pageCount: int
