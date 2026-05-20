from pydantic import BaseModel, Field


class MovieBase(BaseModel):
    title: str
    release_date: str = ""
    poster_path: str = ""
    overview: str = ""
    trailer_key: str = ""


class MovieCreate(MovieBase):
    pass


class MovieUpdate(BaseModel):
    title: str | None = None
    release_date: str | None = None
    poster_path: str | None = None
    overview: str | None = None
    trailer_key: str | None = None


class Movie(MovieBase):
    id: int

    model_config = {"from_attributes": True}


class MovieListResponse(BaseModel):
    results: list[Movie]
    count: int
