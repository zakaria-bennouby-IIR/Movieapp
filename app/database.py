import json
from pathlib import Path

from app.models import Movie, MovieCreate, MovieUpdate

DATA_FILE = Path(__file__).parent.parent / "data" / "movies.json"

SEED_MOVIES: list[dict] = [
    {
        "id": 1,
        "title": "Inception",
        "release_date": "2010-07-16",
        "poster_path": "/9gk7adHYeDvHkCSEqAvQNL75Qrq.jpg",
        "overview": "A thief who steals corporate secrets through dream-sharing technology is offered a chance to regain his old life.",
        "trailer_key": "YoHD9XEInc0",
    },
    {
        "id": 2,
        "title": "The Dark Knight",
        "release_date": "2008-07-18",
        "poster_path": "/qJ2tW6WMUDux911r6m7haRef0WH.jpg",
        "overview": "Batman raises the stakes in his war on crime with the Joker.",
        "trailer_key": "EXeTwQWrcwY",
    },
    {
        "id": 3,
        "title": "Interstellar",
        "release_date": "2014-11-07",
        "poster_path": "/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
        "overview": "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival.",
        "trailer_key": "zSWdZVtXT7E",
    },
]


class MovieRepository:
    def __init__(self) -> None:
        self._movies: dict[int, Movie] = {}
        self._next_id = 1
        self._load()

    def _load(self) -> None:
        if DATA_FILE.exists():
            raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            for item in raw:
                movie = Movie(**item)
                self._movies[movie.id] = movie
                self._next_id = max(self._next_id, movie.id + 1)
        else:
            DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
            for item in SEED_MOVIES:
                movie = Movie(**item)
                self._movies[movie.id] = movie
                self._next_id = max(self._next_id, movie.id + 1)
            self._save()

    def _save(self) -> None:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        payload = [m.model_dump() for m in self._movies.values()]
        DATA_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def list_all(self) -> list[Movie]:
        return sorted(self._movies.values(), key=lambda m: m.id)

    def get(self, movie_id: int) -> Movie | None:
        return self._movies.get(movie_id)

    def create(self, data: MovieCreate) -> Movie:
        movie = Movie(id=self._next_id, **data.model_dump())
        self._movies[movie.id] = movie
        self._next_id += 1
        self._save()
        return movie

    def update(self, movie_id: int, data: MovieUpdate) -> Movie | None:
        existing = self._movies.get(movie_id)
        if existing is None:
            return None
        updated = existing.model_copy(
            update={k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
        )
        self._movies[movie_id] = updated
        self._save()
        return updated

    def delete(self, movie_id: int) -> bool:
        if movie_id not in self._movies:
            return False
        del self._movies[movie_id]
        self._save()
        return True


repository = MovieRepository()
