import os

import httpx
from fastapi import APIRouter, HTTPException, status

from app.database import repository
from app.models import Movie, MovieCreate, MovieListResponse, MovieUpdate

router = APIRouter(prefix="/api/movies", tags=["movies"])

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "22c0aa4a342097dd598f010fd52eb22c")
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"


@router.get("", response_model=MovieListResponse)
def list_movies() -> MovieListResponse:
    movies = repository.list_all()
    return MovieListResponse(results=movies, count=len(movies))


@router.get("/{movie_id}", response_model=Movie)
def get_movie(movie_id: int) -> Movie:
    movie = repository.get(movie_id)
    if movie is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
    return movie


@router.post("", response_model=Movie, status_code=status.HTTP_201_CREATED)
def create_movie(payload: MovieCreate) -> Movie:
    return repository.create(payload)


@router.put("/{movie_id}", response_model=Movie)
def update_movie(movie_id: int, payload: MovieUpdate) -> Movie:
    movie = repository.update(movie_id, payload)
    if movie is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
    return movie


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int) -> None:
    if not repository.delete(movie_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")


@router.post("/sync/tmdb", response_model=MovieListResponse)
async def sync_from_tmdb() -> MovieListResponse:
    """Importe les films populaires TMDB dans la base locale (démonstration POST)."""
    url = f"https://api.themoviedb.org/3/movie/popular?api_key={TMDB_API_KEY}"
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        data = response.json()

    imported: list[Movie] = []
    for item in data.get("results", [])[:10]:
        movie = repository.create(
            MovieCreate(
                title=item.get("title", "Unknown"),
                release_date=item.get("release_date", ""),
                poster_path=item.get("poster_path") or "",
                overview=item.get("overview", ""),
            )
        )
        imported.append(movie)

    return MovieListResponse(results=imported, count=len(imported))


def poster_url(poster_path: str) -> str:
    if not poster_path:
        return ""
    if poster_path.startswith("http"):
        return poster_path
    return f"{TMDB_IMAGE_BASE}{poster_path}"
