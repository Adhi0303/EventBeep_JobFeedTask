# MODULES.md: work list for job-feed-starter

Priority order: P0 first, then P1, then P2 if time allows (budget is 60–90 min).
Status key: ✅ done · ⏳ pending · ➖ skipped on purpose (documented as a known limit)

**Progress:** All build work is done. Backend track deployed at https://eventbeep-jobfeedtask.onrender.com/ and checked live, plus an optional mobile-first page at `/ui` (`7247435`). 37 tests pass (3 original + 12 extra + 22 search/API/UI). Final audit done: dedupe is key-only and the original dedupe-then-filter order is restored (`081f4b9`). Fresher feed = 164 posts. Latest code commit: `081f4b9`.
**Audit vs `ISSUE.md`:** items 1, 2 and 4 done; item 3 (Frontend track) was not the chosen track, but a small `/ui` page was added later at the user's request as an extra.
**Next:** confirm `/ui` is live on Render, final check, submit the form.

---

## P0: Known problems and constraints (must do)

### Bugs (each one broke a test in `tests/test_feed.py`)
| # | Function | Bug | Status |
|---|---|---|---|
| 1 | `normalize_city` | Alias lookup was case-sensitive | ✅ `521a00b` |
| 2 | `min_years` | Took the largest number of a range | ✅ `71ec29a` |
| 3 | `dedupe` | Case-sensitive key, ignored city aliases | ✅ `c82b3c4`, simplified to key-only in `081f4b9` |

### Rules we must not break
- ✅ `tests/test_feed.py` untouched (checked with `git diff` at every step).
- ✅ Names and signatures kept: `load(path="data/jobs.json")`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`.
- ✅ `search(jobs, city=None, role_contains=None, fresher_only=True)` added with the exact signature (`2d04f34`).
- ✅ `GET /jobs?city=Pune&q=analyst` returns a JSON list, newest first.
- ✅ `NOTES.md`, exactly 10 lines (`a8ff07e`).
- ✅ Public GitHub repo, pushed after every step.
- 🟡 `PROMPTS.md` is updated every iteration; paste it into the form at the end.
- ✅ `CLAUDE.md` refreshed for the fixed codebase (`6ffdf50`).

---

## P1: Hidden issues and edge cases

### In `jobfeed/feed.py`
1. ➖ **Dedupe runs before the fresher filter** (original order). 12 fresher posts that repeat an earlier non-fresher post are dropped (164 posts; filtering first gives 176). First changed in `bf63176`, then **reverted in `081f4b9`** because the docstring defines a duplicate as same company+title+city, so the original order is the documented behaviour, and it changes 42 of 126 sample queries. Documented in `NOTES.md`.
2. ✅ **What counts as a duplicate:** same normalized `(company, title, city)`. Removes 94 of 325 posts (25 utm copies + 69 same-key posts that may be distinct jobs). ✅ Explained in `NOTES.md`.
3. ✅ City aliases inside the dedupe key.
4. ✅ URL handling: **removed** in `081f4b9`. It added nothing on the real data (utm copies share the key) and merged different jobs that share a URL.
5. ✅ `load()` reads UTF-8 and works from any folder.
6. ➖ `"intern" in e` substring check would also match e.g. "International". Not in the data; known limit.
7. ➖ `"6 months"` is read as 6 years and `"1.5 years"` as 1. Not in the data; known limit.
8. ✅ Missing `city`/`experience`/`company`/`title` no longer crash.
9. ✅ Newest-first sort with `id` tie-break, in `search()`.
10. ✅ Plain `pytest -q` works (`conftest.py`).

### Data facts
- 325 posts, no missing fields, unique ids, ISO dates (Nov 2026). 12 raw cities → 7 after normalizing (`Navi Mumbai` merges into `Mumbai`).
- Title/experience mismatches exist (e.g. J002 "Senior Software Engineer" + "Fresher"). `is_fresher` uses `experience` only. ✅ Mentioned in `NOTES.md`.

### `search()` spec (all ✅)
- City matched after normalizing both sides (`bangalore` finds Bengaluru posts); blank city = no filter.
- `role_contains`: case-insensitive, trimmed substring of the title; blank = no filter.
- Always deduped, also when `fresher_only=False` (231 posts instead of 164).
- Input is not mutated; each result has a normalized city.

---

## P2: Smart extras

1. ✅ **Tests:** `tests/test_extra.py` (12) and `tests/test_search.py` (22, incl. API and `/ui` via `TestClient`).
2. ✅ `conftest.py` so `pytest -q` works.
3. ✅ **HTTP layer:** `app.py` (FastAPI). `GET /` health check with links, `GET /jobs` with `city`, `q`, `fresher_only`, `limit` (1–500, else 422), `X-Total-Count` header, data loaded once, `/docs` for free.
4. 🟡 `limit` ✅; ➖ `GET /cities` skipped (not required).
5. ✅ `requirements.txt` (`0317a65`) and README, rewritten as a short summary of asked / fixed / extras / run (`376430b`).
6. ✅ GitHub Actions workflow `.github/workflows/test.yml` running `pytest` on push (`6ffdf50`). ✅ Both runs so far are green (`6ffdf50`, `482acea`).
7. ✅ `NOTES.md` (10 lines).
8. 🟡 `PROMPTS.md` kept up to date every iteration.
9. ✅ **Deployed** on Render free tier: https://eventbeep-jobfeedtask.onrender.com/. Checked live: `/` (325 posts), `/jobs` (176 at the time; 164 after the final audit, newest first), `/jobs?city=Pune&q=analyst` (J156), `city=bangalore`, `limit=0` → 422, `/docs`.

10. ✅ **Web page at `/ui`** (`7247435`): `static/index.html`, 122 lines of plain HTML/CSS/JS, no build step. City select (built from the data), title search (300 ms debounce), freshers-only toggle, result count, loading state that mentions the Render wake-up after 3 s, job cards with Apply link, error state with retry, empty state with Reset. Verified in headless Chrome at a 360px viewport (no horizontal scroll; filter, empty, Reset, all-levels 231, slow message). `GET /` only gained a `web_page` link.

**Out of scope (on purpose):** database, auth, Docker, React/SPA tooling or build steps, caching, CORS, rewriting the module structure.

---

## What's pending, in order

1. Confirm `/ui` works on the live Render URL (Render redeploys from `main`).
2. Final check: repo is public, README and `NOTES.md` read well, live URL opens (wake the free instance shortly before submitting).
3. Submit the form before **Thu 10 Dec 2026, 11:59 pm IST**: repo link as "link to your answer sheet", live URL under "Your answers", `NOTES.md` text, `PROMPTS.md` prompts, joining date, commute, 12-month goal, expected CTC.
4. Be ready to change your own code live on a call (`feed.py` is about 90 lines).
