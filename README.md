# job-feed-starter

Fresher job feed in Python + FastAPI: cleans `data/jobs.json` (325 fictional posts) into a deduped, normalized feed with city/title search and a mobile-first web UI.

---

## Live Links & Auto CI

| Resource | URL |
|---|---|
| **Mobile-First Web UI** | https://eventbeep-jobfeedtask.onrender.com/ui |
| **API Health Check** | https://eventbeep-jobfeedtask.onrender.com/ |
| **Sample Query (`Pune` + `analyst`)** | https://eventbeep-jobfeedtask.onrender.com/jobs?city=Pune&q=analyst |
| **Interactive Swagger Docs** | https://eventbeep-jobfeedtask.onrender.com/docs |
| **GitHub Repo** | https://github.com/Adhi0303/EventBeep_JobFeedTask |
| **Auto CI (GitHub Actions)** | https://github.com/Adhi0303/EventBeep_JobFeedTask/actions |

> **Render free tier:** If idle for ~15 minutes, the first request can take up to ~1 minute to wake up.

---

## Task Checklist (`ISSUE.md`)

| Requirement | Status |
|---|---|
| Fix 3 failing tests without editing `tests/test_feed.py` | ✅ Done (`tests/test_feed.py` untouched) |
| Backend: `search(jobs, city=None, role_contains=None, fresher_only=True)` | ✅ Done in `jobfeed/feed.py` |
| Backend: `GET /jobs?city=Pune&q=analyst`, JSON sorted newest first | ✅ Done in `app.py` + live on Render |
| `NOTES.md` (max 10 lines) | ✅ Done (10 lines) |
| Frontend UI (optional extra on top of API) | ✅ Bonus `/ui` page (`static/index.html`) |

---

## API Routes & Request / Response

| Method & Route | Description |
|---|---|
| `GET /` | Health check JSON, dataset count (`325`), endpoint links, and param guide |
| `GET /jobs` | Filtered JSON list sorted newest first (`posted_on` desc, `id` asc tie-break) |
| `GET /ui` | Plain HTML/CSS/JS mobile-first UI consuming `/jobs` |
| `GET /docs` | Auto-generated OpenAPI / Swagger UI |

**Query parameters for `GET /jobs` (all optional):**
- `city` — City or alias, case-insensitive (`bangalore` → `Bengaluru`, `gurgaon` → `Gurugram`, `delhi` → `New Delhi`, `navi mumbai` → `Mumbai`)
- `q` — Case-insensitive substring match on job `title`
- `fresher_only` — `true` (default, `164` posts) or `false` (`231` deduped posts across all levels)
- `limit` — Max items to return (`1–500`; invalid values return `422`)
- **Response header:** `X-Total-Count` reports total matches before `limit`

**Sample Request:**
```http
GET https://eventbeep-jobfeedtask.onrender.com/jobs?city=Pune&q=analyst
```

**Sample Response (`200 OK`, `X-Total-Count: 1`):**
```json
[
  {
    "id": "J156",
    "title": "Data Analyst",
    "company": "Acme Labs",
    "city": "Pune",
    "experience": "0-2 yrs",
    "posted_on": "2026-11-13",
    "url": "https://jobs.example.com/156"
  }
]
```

---

## What Was Fixed & Added

- **`normalize_city`:** Case-insensitive alias lookup (`c.lower()`), falling back to `.title()`.
- **`min_years`:** Uses `min(...)` instead of `nums[-1]`, so `"0-2 yrs"` → `0` and `"1-3 years"` → `1`.
- **`dedupe`:** Case-insensitive, whitespace-trimmed `(company, title, normalized_city)` key; the first post wins. The 25 `?utm_source` copies share that key, so no URL check is needed (and a URL check would merge different jobs that share a URL).
- **`fresher_feed` / `search`:** Keep the original order: dedupe first, then the fresher filter, so the feed is `164` posts (see Known limits).
- **Hardening & Extras:** UTF-8 + path-safe `load()`, `None`-safe field access, `/ui` page (sticky search, city filter, freshers-only toggle, result count, reset state), and `34` extra tests (`37` total).

---

## Auto CI & Local Setup

GitHub Actions (`.github/workflows/test.yml`) runs `python -m pytest -q` on Python `3.12` on every `push` and `pull_request`.

```bash
python -m pip install -r requirements.txt
python -m pytest -q                 # runs all 37 tests
python -m uvicorn app:app --reload  # local API at http://127.0.0.1:8000
```

---

## Key Files & Known Limits

- **Files:** `jobfeed/feed.py` (core logic), `app.py` (FastAPI), `static/index.html` (UI), `tests/test_feed.py` (untouched), `tests/test_extra.py` + `tests/test_search.py` (34 tests), `NOTES.md`, `PROMPTS.md`, `MODULES.md`.
- **Known limits (documented in `NOTES.md`):**
  - Dedupe follows the docstring `(company, title, city)` rule, dropping `~69` same-key posts that may be different jobs (`231` of `325` kept). It runs before the fresher filter, so `12` fresher posts that repeat an earlier non-fresher post are dropped too (filtering first would give `176` freshers; matching on URL only, `~206`).
  - `"intern"` substring matching would match `"International"`, and `"6 months"` would parse as `6` years (neither appears in `data/jobs.json`).
  - Experience-only filtering trusts `experience` even when `title` contradicts it (e.g., `J002` `"Senior Software Engineer"` + `"Fresher"`).
