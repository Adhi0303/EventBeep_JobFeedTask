# job-feed-starter

Fresher job feed: `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it as a JSON API with city and title search.

**Live:** https://eventbeep-jobfeedtask.onrender.com/ · [web page](https://eventbeep-jobfeedtask.onrender.com/ui) · [example](https://eventbeep-jobfeedtask.onrender.com/jobs?city=Pune&q=analyst) · [docs](https://eventbeep-jobfeedtask.onrender.com/docs)
(Render free tier: the first request after about 15 idle minutes can take up to a minute.)

## What was asked and what was done

| Asked (`ISSUE.md`) | Status |
|---|---|
| Make the 3 failing tests pass without editing them | Done. `tests/test_feed.py` is untouched. |
| Backend: `search(jobs, city=None, role_contains=None, fresher_only=True)` | Done in `jobfeed/feed.py`. |
| Backend: `GET /jobs?city=Pune&q=analyst`, JSON, newest first | Done in `app.py`, deployed on Render. |
| `NOTES.md`, max 10 lines | Done. |
| Frontend track | Optional extra, not the main track: a small page at `/ui` on top of the API. |

## What was fixed

- `normalize_city`: alias lookup now ignores case.
- `min_years`: takes the smallest number, so `"0-2 yrs"` is 0.
- `dedupe`: ignores case, city aliases and URL tracking params (`?utm_source=...`).
- `fresher_feed` (no test caught this): it deduped before filtering, so senior posts hid fresher ones. Now it filters first. Feed: 164 → 176 posts.

## Extras

- `search()` matches cities by alias (`bangalore` finds Bengaluru), ignores case in titles, sorts newest first with an `id` tie-break, never mutates its input, and dedupes even with `fresher_only=False`.
- Web page at `/ui` (`static/index.html`, plain HTML/CSS/JS, no build step): city filter, title search, freshers-only toggle, result count, loading state, job cards with an Apply link, empty state with Reset. Checked at a 360px viewport.
- API: `limit` parameter (1–500, else 422), `fresher_only`, total count in the `X-Total-Count` header, a health check at `/` and interactive docs at `/docs`.
- 30 extra tests (33 total) in `tests/test_extra.py` and `tests/test_search.py`; 8 of the 10 in `test_extra.py` fail on the original code.
- `load()` works from any folder and reads UTF-8; missing fields don't crash; `conftest.py` makes plain `pytest -q` work.
- GitHub Actions runs the tests on every push.

## Run it

```
python -m pip install -r requirements.txt
python -m pytest -q                      # tests (one test: add ::test_name)
python -m uvicorn app:app --reload       # API on http://127.0.0.1:8000
```

`GET /jobs` parameters (all optional): `city`, `q` (title text), `fresher_only` (default `true`), `limit`.

## Known limits

- Duplicates are matched on company + title + city (as the original docstring says), which also drops about 69 posts that may be different jobs. See `NOTES.md`.
- `"International"` would count as an internship and `"6 months"` is read as 6 years; neither appears in the data.

More: `NOTES.md` (what broke and what changed), `PROMPTS.md` (AI prompts used), `MODULES.md` (work list and status).
