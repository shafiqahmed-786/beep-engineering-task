"""HTTP API for the job feed. Run: uvicorn app:app --reload"""
from pathlib import Path

from fastapi import FastAPI

from jobfeed.feed import load, search

app = FastAPI(title="Job Feed")

# Resolved from this file's location, so the server can be started
# from any working directory.
JOBS = load(Path(__file__).resolve().parent / "data" / "jobs.json")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """Fresher-friendly jobs, newest first. ``q`` matches the title."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
