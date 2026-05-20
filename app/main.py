from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import movies

app = FastAPI(
    title="MovieApp API",
    description="API REST pour l'application mobile MovieApp",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(movies.router)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "movieapp-backend"}
