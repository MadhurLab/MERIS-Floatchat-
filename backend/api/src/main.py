from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from backend.api.src.routes.query import router as query_router
from backend.api.src.routes.floats import router as floats_router


app = FastAPI(
    title="MERIS API",
    description="Conversational Intelligence for Ocean Data",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=os.getenv("MERIS_CORS_ORIGIN_REGEX", r"https://.*[.]vercel[.]app"),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    query_router,
    prefix="/api",
)

app.include_router(
    floats_router,
    prefix="/api",
)


@app.get("/")
def root():
    return {
        "name": "MERIS",
        "description": "Conversational Intelligence for Ocean Data",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "meris-api",
    }