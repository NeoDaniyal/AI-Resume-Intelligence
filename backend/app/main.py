import logging
import os
import time
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database.collections import initialize_collections
from app.database.mongodb import (
    close_mongodb_connection,
    connect_to_mongodb,
    get_database,
)
from app.routes.gap_analysis import router as gap_analysis_router
from app.routes.job_matching import router as job_matching_router
from app.routes.resume import router as resume_router  # Note: change to app.routes.resumes if file is plural
from app.routes.resume_builder import router as resume_builder_router
from app.routes.resume_editor import router as resume_editor_router
from app.routes.resume_pdf import router as resume_pdf_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        connect_to_mongodb()
        initialize_collections()
        logger.info("AI Resume Intelligence Studio API started.")
    except Exception:
        logger.exception("MongoDB connection failed during startup; check /system-health.")
    yield
    close_mongodb_connection()


app = FastAPI(
    title="AI Resume Intelligence Studio API",
    description="End-to-end NLP resume analysis, semantic job matching, LLM resume studio, and ATS PDF export.",
    version="2.0.0",
    lifespan=lifespan,
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
extra_origin = os.getenv("FRONTEND_URL")
if extra_origin:
    origins.extend(
        origin.strip() for origin in extra_origin.split(",") if origin.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "X-Process-Time-Ms"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Check backend logs."},
    )


app.include_router(resume_router)
app.include_router(job_matching_router)
app.include_router(gap_analysis_router)
app.include_router(resume_builder_router)
app.include_router(resume_editor_router)
app.include_router(resume_pdf_router)


@app.get("/")
def root():
    return {"message": "AI Resume Intelligence Studio API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "AI Resume Intelligence"}


@app.get("/database-health")
def database_health_check():
    try:
        db = get_database()
        db.command("ping")
        return {"status": "healthy", "service": "Database"}
    except Exception:
        logger.exception("Database health check failed.")
        raise HTTPException(status_code=503, detail="Database unavailable.")


@app.get("/system-health")
async def system_health_check():
    """Verify MongoDB and local Ollama LLM availability for the frontend studio."""
    db_ok = False
    llm_ok = False
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

    try:
        db = get_database()
        db.command("ping")
        db_ok = True
    except Exception:
        db_ok = False

    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            resp = await client.get(f"{ollama_url}/api/tags")
            llm_ok = resp.status_code == 200
    except Exception:
        llm_ok = False

    return {
        "api": "healthy",
        "database": "healthy" if db_ok else "unavailable",
        "llm_engine": "healthy" if llm_ok else "unavailable",
    }