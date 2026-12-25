from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.collections import router as collections_router
from app.api.ask import router as ask_router
from app.config import settings

app = FastAPI(title="Last Broadcast API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(collections_router, prefix="/api/v1")
app.include_router(ask_router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
