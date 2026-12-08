# AI prompts used

Tool: Claude Code (Anthropic), run inside this repo. Prompts are condensed from the original wording: filler removed, every technical requirement kept. Each one ends with its outcome. Questions about setting up Claude Code itself are left out because they aren't about this task.

## Standing instructions
- Never edit `tests/test_feed.py`; keep function names and signatures (hidden tests).
- Commit each step separately and push to `origin/main` (https://github.com/Adhi0303/EventBeep_JobFeedTask.git).
- After every iteration, update `MODULES.md` (status) and `PROMPTS.md` (this file).
- Keep this file short and technical: no buzzwords, keep every technical requirement.

## Prompts

1. **Understand the repo.** Read the whole repo. Explain what the project is, what the task requires, and which add-ons could enhance it.
   *Outcome:* confirmed 3 failing tests; found a 4th bug (dedupe ran before the fresher filter) and the `?utm_source` duplicate posts.

2. **`/init`.** Analyze the codebase and create `CLAUDE.md` (commands, architecture).
   *Outcome:* `CLAUDE.md`; noted that plain `pytest` needs `python -m pytest` until `conftest.py` exists.

3. **Analysis only, no code changes.** Read `PROJECT_GUIDE.md`, `ISSUE.md`, `jobfeed/feed.py`, `tests/test_feed.py`; inspect `data/jobs.json`. Do not edit code or pick a track. Write `MODULES.md` with three priority sections: **P0** known problems and constraints (every bug and rule from `ISSUE.md` and the tests, plus constraints to keep for hidden tests); **P1** hidden issues and edge cases in `feed.py` and `jobs.json` that `ISSUE.md` doesn't mention; **P2** small, high-value extras without over-engineering. Keep it concise. Then stop and give a step-by-step workflow to fix them one by one.
   *Outcome:* `MODULES.md` and a 9-step workflow.

4. **Step 1, baseline.** Install pytest if missing, run the tests to confirm the 3 failures, and create `PROMPTS.md`.
   *Outcome:* 3 failed, as expected.

5. **Housekeeping + Step 2.** Add `PROJECT_GUIDE.md`, `__pycache__/`, `.pytest_cache/` to `.gitignore`; revert the accidental blank line at line 1 of `jobfeed/feed.py`; commit `CLAUDE.md`, `MODULES.md`, `PROMPTS.md`, `.gitignore`. Then fix `normalize_city`, verify 1 test passes, commit.
   *Outcome:* `45463e6`, `521a00b`.

6. **Push.** Push the codebase to the GitHub repo above, and push again after every main fix.
   *Outcome:* remote `origin` pushed; standing push rule set.

7. **Steps 3–7.** Run in order, each as its own commit pushed to `main`; append the prompt to `PROMPTS.md`; never edit `tests/test_feed.py`; stop before Step 8 so the track can be chosen.
   *Outcome:* `min_years` (`71ec29a`), `dedupe` (`c82b3c4`), filter-before-dedupe, feed 164 → 176 (`bf63176`), hardening and `conftest.py` (`2f39771`), `tests/test_extra.py` (`4a797da`).

8. **Status.** Update `MODULES.md`; list what is pending and the next task.
   *Outcome:* `fc0570a`; next task was choosing the track.

9. **Step 8, Backend track.**
   - `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py`, following the P1 specs: normalize both sides of the city match; case-insensitive, trimmed `role_contains`; sort by `posted_on` newest first with an `id` tie-break; do not mutate input; dedupe even when `fresher_only=False`.
   - `app.py` (FastAPI): `GET /jobs` with `city`, `q`, `fresher_only`, optional `limit`; and `GET /` as a health check with links that reads cleanly in a browser.
   - `tests/test_search.py` covering `search()` and FastAPI `TestClient` cases; run `python -m pytest -q`; update `PROMPTS.md`; commit and push.
   - After every iteration, update `MODULES.md` and `PROMPTS.md`.
   *Outcome:* `2d04f34`. 31 tests pass; live server checked (`/`, `/jobs?city=Pune&q=analyst`, `/docs`, `limit=0` → 422).

10. **Packaging, CI, Render.** Use Render's free tier.
    - Create `requirements.txt` (fastapi, uvicorn, httpx, pytest); update `README.md` with setup, test and run instructions.
    - Refresh `CLAUDE.md` for the fixed codebase; add `.github/workflows/test.yml` running pytest on push.
    - Update `MODULES.md` and `PROMPTS.md`; commit; push to `main`.
    - Give exact step-by-step Render deploy instructions. After the live URL is sent back: add it to `README.md` and write `NOTES.md` (max 10 lines).
    *Outcome:* `0317a65` (requirements, README; verified in a clean venv: 31 passed), `6ffdf50` (CLAUDE.md, CI workflow). Render steps given; waiting for the live URL.

11. **Live URL.** Deployed on Render: https://eventbeep-jobfeedtask.onrender.com/. Add it to `README.md` and write `NOTES.md` (max 10 lines). (Also asked whether a Vercel deploy suggestion email came from me: it was an automatic notice from Vercel's GitHub integration; nothing was deployed there.)
    *Outcome:* live site checked (`/`, `/jobs`, `/jobs?city=Pune&q=analyst`, alias, `limit=0` → 422, `/docs`); CI green; README `dc7a78d`, `NOTES.md` `a8ff07e`.

12. **Audit, README, UI question.** Check everything in the task is done and list the extras. Rewrite `README.md` short and quick to read, covering all work. Answer yes or no on adding a simple front-end UI instead of raw JSON.
    *Outcome:* `376430b`. Audit: all required items done; Frontend track skipped on purpose. UI answer: no (task says one track; `/docs` already gives a clickable page).

13. **Add a front end.** Add a minimal, clean, mobile-first page served from the FastAPI app at `GET /ui`; do not change `GET /`.
    - One plain HTML/CSS/vanilla JS file `static/index.html` (about 120–160 lines, no build tools, works from 360px).
    - Fetch `/jobs` with `city`, `q` and an optional `fresher_only` toggle; show result count, a loading state (mention the Render wake-up if slow), job cards (title, company, city, experience, posted_on, Apply link) and an empty state with Reset.
    - Serve it at `GET /ui` in `app.py`, add `/ui` to the links in `GET /`, add a test in `tests/test_search.py` that `GET /ui` returns 200 HTML.
    - Update `README.md`, `NOTES.md` (max 10 lines; drop "frontend page" from "Threw away"), `MODULES.md`, `PROMPTS.md`. Run `python -m pytest -q`, check `tests/test_feed.py` is untouched, commit, push.
    *Outcome:* `7247435` (page, route, 2 tests; 33 pass; 122-line page checked in headless Chrome at 360px) and `3d9c87e` (docs). This reverses the earlier "no UI" answer in prompt 12 at the user's request.

14. **Final audit.** Make sure everything works as the task says: all test cases, hidden conditions, found and fixed issues, no missed edge cases; make sure everything is done properly before submitting.
    - Probed `dedupe`, `fresher_feed`, `search` and the API with hidden-test-style inputs (all 10 real experience labels, all 12 raw cities, alias and whitespace forms, 11 valid and 5 invalid API calls, constant-URL helper data, missing and numeric ids).
    - Found two problems in my own earlier choices: the URL rule in `dedupe` added nothing on real data and merged different jobs sharing a URL; and filter-before-dedupe redefined "duplicate" (42 of 126 sample queries change; the docstring and original order define dedupe first).
    - Fixed both, made the `search` sort key safe for numeric or missing ids, updated tests, README, NOTES.md (10 lines), CLAUDE.md, MODULES.md, PROMPTS.md.
    *Outcome:* `081f4b9` (code and tests: 37 pass, `tests/test_feed.py` untouched). Feed is 164 posts; `fresher_only=False` gives 231.
