# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A take-home hiring task (EventBeep, Engineering Backend/Frontend). A tiny Python job feed that cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed. The tasks are in `ISSUE.md`; `PROJECT_GUIDE.md` (untracked, personal notes) has the full brief, deadline and submission checklist. Expected effort is 60–90 minutes and the author must be able to modify the code live on a call, so keep changes small, plain and explainable: no databases, auth, Docker or heavy frameworks.

## Commands

```
python -m pip install pytest
python -m pytest -q                                   # all tests
python -m pytest -q tests/test_feed.py::test_dedupe_ignores_case_and_tracking_params   # one test
```

Use `python -m pytest`, not bare `pytest`: there is no `conftest.py`/`pytest.ini`, so bare `pytest` fails with `ImportError` on `jobfeed` (repo root is not on `sys.path`). Run from the repo root, because `load()` defaults to the relative path `data/jobs.json`.

## Hard constraints

- **Never edit `tests/test_feed.py`.** Fixes must make it pass as written. Put new tests in separate files (e.g. `tests/test_search.py`).
- **Hidden tests run against this code**: keep the names and signatures of `load`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`, and the required `search(jobs, city=None, role_contains=None, fresher_only=True)`.
- `NOTES.md` (to be written) is limited to 10 lines: what broke, what changed, what was thrown away.

## Architecture (`jobfeed/feed.py`)

A pipeline of pure functions over a list of job dicts (`id, title, company, city, experience, posted_on, url`):

`load` → `dedupe` → `is_fresher` (via `min_years`) → `normalize_city` on output, composed in `fresher_feed`.

- `normalize_city`: maps aliases via `CITY_ALIASES` (lowercase keys: bangalore→Bengaluru, gurgaon→Gurugram, delhi→New Delhi, navi mumbai→Mumbai), else title-cases.
- `min_years`: lowest year count a post accepts; "Fresher"/"Internship" → 0; unparseable → `None` (treated as not-fresher).
- `is_fresher`: `min_years <= 1`.
- `dedupe`: keeps the first of posts sharing a key.
- `search` (backend track, to add): filter by normalized city and case-insensitive title substring, optionally fresher-only, sorted by `posted_on` (ISO dates, string sort works) newest first. The HTTP endpoint `GET /jobs?city=&q=` should be a thin wrapper around it.

## Known bugs and data quirks (the actual task)

- `normalize_city` looks up the alias without lowercasing.
- `min_years` takes the last number (`nums[-1]`), so `"0-2 yrs"` → 2; must take the smallest.
- `dedupe` key is case-sensitive, ignores city aliases, and ignores URLs. 25 posts (J301+) are exact copies of earlier posts with `?utm_source=feed` appended to the URL.
- Not covered by tests: `fresher_feed` dedupes **before** filtering, so a senior post can shadow a fresher post with the same company/title/city. Many same-key posts are distinct jobs (only 231 unique company/title/city keys across 325 posts), so the dedupe rule choice changes the feed size noticeably (roughly 164–206 freshers depending on rule and order). Document whichever rule is chosen in `NOTES.md`.
- Titles and experience can disagree (e.g. J002 "Senior Software Engineer" + "Fresher"). Keep `is_fresher` driven only by `experience`.
- Raw city values mix casing and aliases: `PUNE`/`Pune`, `bangalore`/`Bengaluru`, `Gurgaon`/`Gurugram`, `Delhi`/`New Delhi`, `Navi Mumbai`, `Remote`.
