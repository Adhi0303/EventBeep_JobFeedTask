# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A take-home hiring task (EventBeep, Engineering Backend/Frontend), Backend track chosen. A small Python job feed: `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it with FastAPI, plus an optional mobile-first page at `/ui`. The task is in `ISSUE.md`. `PROJECT_GUIDE.md` is gitignored personal notes (deadline, submission form); never commit it. The author must be able to change the code live on a call, so keep changes small and plain: no database, auth, Docker or frontend tooling.

## Commands

```
python -m pip install -r requirements.txt
python -m pytest -q                                   # all tests (plain `pytest -q` also works)
python -m pytest -q tests/test_search.py::test_city_matches_aliases_and_case_on_both_sides   # one test
python -m uvicorn app:app --reload                    # API on http://127.0.0.1:8000 (docs at /docs)
```

Run from the repo root: `load()` defaults to `data/jobs.json` (it also falls back to the repo root, so other folders work). Render start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`. CI (`.github/workflows/test.yml`) runs `python -m pytest -q` on push.

## Hard constraints

- **Never edit `tests/test_feed.py`** (the original tests). Add new tests in separate files.
- **Hidden tests run against this code**: keep the names and signatures of `load`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed` and `search(jobs, city=None, role_contains=None, fresher_only=True)`; keep `GET /jobs?city=&q=` returning a JSON list, newest first.
- `NOTES.md` is limited to 10 lines (what broke, what changed, what was thrown away).
- After every iteration: update `MODULES.md` (status) and `PROMPTS.md` (short, technical, outcome per prompt), commit each step separately and push to `origin/main`.

## Architecture

`jobfeed/feed.py` is a set of pure functions over a list of job dicts (`id, title, company, city, experience, posted_on, url`). Inputs are never mutated; results are copies with a normalized city.

- `normalize_city`: lowercase lookup in `CITY_ALIASES` (bangalore→Bengaluru, gurgaon→Gurugram, delhi→New Delhi, navi mumbai→Mumbai), else title-case.
- `min_years` / `is_fresher`: smallest number in the experience label; "Fresher"/"Internship" = 0; no number = `None` (not fresher); fresher means `<= 1`.
- `dedupe`: a post is a duplicate if its `(company, title, city)` key (lowercased, trimmed, city normalized) was already seen; first occurrence wins, order kept. The URL is deliberately not used: it removes nothing extra on the real data (the `?utm_source` copies share the key) and would merge different jobs that share a URL.
- `fresher_feed`: dedupes **first**, then filters for freshers, then normalizes cities. This is the original order and follows the docstring's definition of a duplicate; filtering first would give 176 posts instead of 164 and change 42 of 126 sample queries, so don't reorder it.
- `search`: same cleaning as `fresher_feed` (dedupes even with `fresher_only=False`), then filters by normalized city and case-insensitive trimmed title substring, sorted by `posted_on` descending with `id` ascending as tie-break.

`app.py` is a thin wrapper: `get_jobs()` loads the data once (`lru_cache`), `GET /jobs` calls `search()` and applies `limit` after the sort (total in the `X-Total-Count` header; `limit` outside 1–500 gives 422), `GET /` is a health check with links. `GET /ui` serves `static/index.html`: one plain HTML/CSS/JS file with no build step that fetches `/jobs` (city, q, fresher_only) and renders cards, a loading state, and an empty state with Reset.

## Data facts and known limits

- 325 posts; the feed is 164 posts (231 with `fresher_only=False`). 25 posts (J301+) are copies of earlier posts with `?utm_source=feed` on the URL, 12 of them with UPPERCASE titles.
- The key rule also drops about 69 posts that share company/title/city with an earlier post but may be different jobs, and (because dedupe runs first) 12 fresher posts that repeat an earlier non-fresher post. This follows the `dedupe` docstring and is documented in `NOTES.md`.
- Titles and experience can disagree (J002 "Senior Software Engineer" + "Fresher"); `is_fresher` uses `experience` only.
- Not handled: a label containing "intern" as a substring (e.g. "International") counts as 0 years, and "6 months" is read as 6 years. Neither appears in the data.
