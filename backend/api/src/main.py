from fastapi import FastAPI

from backend.api.src.routes.query import router as query_router


app = FastAPI(
    title="MERIS API",
    description="Conversational Intelligence for Ocean Data",
    version="0.1.0",
)


app.include_router(
    query_router,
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