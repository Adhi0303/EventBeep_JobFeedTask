"""HTTP API for the fresher job feed.

Run locally:  python -m uvicorn app:app --reload
Docs:         http://127.0.0.1:8000/docs
"""
from functools import lru_cache
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query, Response
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

app = FastAPI(
    title="Fresher Job Feed",
    description="Fresher-only job feed with city and title search, newest first.",
)


@lru_cache(maxsize=1)
def get_jobs():
    """Read data/jobs.json once and reuse it for every request."""
    return load()


@app.get("/")
def root():
    """Health check and a list of useful links, so the root URL is readable in a browser."""
    return {
        "status": "ok",
        "service": "Fresher Job Feed",
        "jobs_in_data": len(get_jobs()),
        "links": {
            "web_page": "/ui",
            "all_fresher_jobs": "/jobs",
            "pune_analyst_example": "/jobs?city=Pune&q=analyst",
            "api_docs": "/docs",
        },
        "params": {
            "city": "city name or alias, case-insensitive (bangalore = Bengaluru)",
            "q": "text to find in the job title, case-insensitive",
            "fresher_only": "true (default) or false to include all experience levels",
            "limit": "max number of results (1-500)",
        },
    }


@app.get("/ui", include_in_schema=False)
def ui():
    """The mobile-first web page; it fetches its data from /jobs."""
    return FileResponse(Path(__file__).parent / "static" / "index.html", media_type="text/html")


@app.get("/jobs")
def list_jobs(
    response: Response,
    city: Optional[str] = Query(None, description="City or alias, e.g. Pune or bangalore"),
    q: Optional[str] = Query(None, description="Text to find in the job title, e.g. analyst"),
    fresher_only: bool = Query(True, description="Only fresher-friendly posts"),
    limit: Optional[int] = Query(None, ge=1, le=500, description="Maximum number of results"),
):
    """Matching jobs as a JSON list, newest first. Total matches are in the X-Total-Count header."""
    jobs = search(get_jobs(), city=city, role_contains=q, fresher_only=fresher_only)
    response.headers["X-Total-Count"] = str(len(jobs))
    return jobs[:limit] if limit else jobs
