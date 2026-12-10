"""HTTP API for the job feed. Run with: uvicorn jobfeed.api:app --reload"""
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import RedirectResponse

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)  # loaded once at startup; a missing file fails fast

app = FastAPI(title="Job Feed API")


@app.get("/", include_in_schema=False)
def root():
    """Send visitors of the bare URL to the interactive docs instead of a 404."""
    return RedirectResponse(url="/docs")


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(None, max_length=50, description="City, e.g. Pune or bangalore"),
    q: str | None = Query(None, max_length=100, description="Text the job title must contain"),
    fresher_only: bool = Query(True, description="Only posts that accept 0-1 years"),
):
    """Search jobs, newest first. An empty result is still 200 with count 0."""
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}
