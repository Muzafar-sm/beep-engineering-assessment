"""Minimal HTTP API over the in-memory job feed."""
from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)

app = FastAPI(title="Job Feed")


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None),
    fresher_only: bool = Query(default=True),
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
