# job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
and `app.py` serves it over HTTP with city and title search. Task details: `ISSUE.md`. Fix notes: `NOTES.md`.

## Live API

https://eventbeep-jobfeedtask.onrender.com/

- Example: https://eventbeep-jobfeedtask.onrender.com/jobs?city=Pune&q=analyst
- Docs: https://eventbeep-jobfeedtask.onrender.com/docs
- Hosted on Render's free tier: after about 15 minutes idle, the first request can take up to a minute to wake it.

## Setup

```
python -m pip install -r requirements.txt
```

## Run the tests

```
python -m pytest -q
```

Run one test: `python -m pytest -q tests/test_search.py::test_jobs_limit_caps_results_but_reports_total`

## Run the API

```
python -m uvicorn app:app --reload
```

Then open http://127.0.0.1:8000/ (health check and links) or http://127.0.0.1:8000/docs (interactive docs).

### Endpoints

| Route | What it does |
|---|---|
| `GET /` | Health check with example links |
| `GET /jobs` | Fresher jobs as a JSON list, newest first |

`GET /jobs` parameters, all optional:

| Parameter | Meaning |
|---|---|
| `city` | City or alias, case-insensitive (`bangalore` finds Bengaluru posts) |
| `q` | Text to find in the job title, case-insensitive |
| `fresher_only` | `true` (default) or `false` to include all experience levels |
| `limit` | Maximum number of results, 1–500 (the total is in the `X-Total-Count` header) |

Example: `GET /jobs?city=Pune&q=analyst`

### Use it from Python

```python
from jobfeed.feed import load, search

jobs = load()
search(jobs, city="Pune", role_contains="analyst")   # fresher_only=True by default
```
