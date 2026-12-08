# MODULES.md: work list for job-feed-starter

Priority order: P0 first, then P1, then P2 if time allows (budget is 60–90 min).
Status key: ✅ done · ⏳ pending · ➖ skipped on purpose (documented as a known limit)

**Progress:** Steps 1–7 done (commits `45463e6`…`4a797da`). 3/3 original tests + 10 extra tests pass; fresher feed = 176 posts. **Next: Step 8, choose the track (Backend recommended).**

---

## P0: Known problems and constraints (must do)

### Bugs (each one broke a test in `tests/test_feed.py`)
| # | Function | Bug | Status |
|---|---|---|---|
| 1 | `normalize_city` | Alias lookup was case-sensitive | ✅ `521a00b` |
| 2 | `min_years` | Took the largest number of a range | ✅ `71ec29a` |
| 3 | `dedupe` | Case-sensitive key, ignored city aliases and URL tracking params | ✅ `c82b3c4` |

### Rules we must not break
- ✅ `tests/test_feed.py` untouched (checked with `git diff` at every step).
- ✅ Names and signatures kept: `load(path="data/jobs.json")`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`.
- ⏳ Track work must use exactly `search(jobs, city=None, role_contains=None, fresher_only=True)` and `GET /jobs?city=Pune&q=analyst`, JSON sorted **newest first**.
- ⏳ `NOTES.md`, max **10 lines**: what broke, what changed, what was thrown away.
- ✅ Public GitHub repo, pushed after every step.
- ⏳ Keep logging prompts in `PROMPTS.md` (ongoing; paste into the form at the end).

---

## P1: Hidden issues and edge cases

### In `jobfeed/feed.py`
1. ✅ **Dedupe ran before the fresher filter**, so senior posts hid fresher ones. Fixed in `bf63176`: 164 → 176 posts.
2. ✅ **What counts as a duplicate:** same normalized `(company, title, city)` **or** same URL minus query/fragment. Removes 94 of 325 posts (25 utm copies + 69 same-key posts that may be distinct jobs). ⏳ Explain this choice in `NOTES.md`.
3. ✅ City aliases inside the dedupe key.
4. ✅ URL canonicalization: drops `?query`, `#fragment`, trailing `/`, lowercases (any tracking param, not only `utm_source`).
5. ✅ `load()` reads UTF-8 and works from any folder.
6. ➖ `"intern" in e` substring check would also match e.g. "International". Not in the data; mention as a known limit.
7. ➖ `"6 months"` is read as 6 years and `"1.5 years"` as 1. Not in the data; mention as a known limit.
8. ✅ Missing `city`/`experience`/`company`/`title` no longer crash.
9. ⏳ Newest-first sort with a deterministic tie-break (`id`): belongs in `search()`.
10. ✅ Plain `pytest -q` works (`conftest.py`).

### Data facts (unchanged)
- 325 posts, no missing fields, unique ids, ISO dates (Nov 2026). 12 raw cities → 7 after normalizing (`Navi Mumbai` merges into `Mumbai`).
- Title/experience mismatches exist (e.g. J002 "Senior Software Engineer" + "Fresher"). `is_fresher` uses `experience` only. ⏳ Mention in `NOTES.md`.

### For `search()` (⏳ all pending, part of the track)
- Normalize both sides of the city match (`bangalore` finds Bengaluru posts).
- `role_contains`: case-insensitive substring of `title`, trimmed; empty/whitespace = no filter.
- `fresher_only=True` reuses the `fresher_feed` cleaning; decide whether `fresher_only=False` still dedupes (recommended: yes).
- Don't mutate the input.

---

## P2: Smart extras

1. 🟡 **Tests:** `tests/test_extra.py` ✅ (10 tests for the feed fixes). ⏳ `tests/test_search.py` once `search()` exists.
2. ✅ `conftest.py` so `pytest -q` works.
3. ⏳ **HTTP layer (Backend):** FastAPI `app.py`, `GET /jobs` calling `search()`, data loaded once at startup, `TestClient` test. (Frontend track instead: single mobile-first page.)
4. ⏳ Optional: `limit` param, `GET /cities` with counts.
5. ⏳ `requirements.txt` + README (it still says "Three tests fail today"; update it, add run commands and the live URL).
6. ⏳ GitHub Actions workflow running `pytest` on push.
7. ⏳ `NOTES.md` (10 honest lines).
8. 🟡 `PROMPTS.md` is kept up to date every step.

**Out of scope (on purpose):** database, auth, Docker, React/SPA tooling, caching, rewriting the module structure.

---

## What's pending, in order

1. **Step 8: choose the track** (blocked on you).
2. Build it: `search()` → `tests/test_search.py` → HTTP endpoint (or the page) → deploy.
3. `requirements.txt`, README update, optional CI workflow.
4. `NOTES.md` (10 lines), final `PROMPTS.md`, check the repo is public and the live URL works.
5. Submit the form before **Thu 10 Dec 2026, 11:59 pm IST** (joining date, commute, 12-month goal, expected CTC).
