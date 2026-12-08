What broke: normalize_city looked up aliases without lowercasing; min_years took the largest number ("0-2 yrs" became 2); dedupe was case-sensitive and ignored city aliases, so the case-changed ?utm_source copies survived.
Noticed, left as is: dedupe runs before the fresher filter (as in the original), so 12 fresher posts that repeat an earlier non-fresher post are dropped. Feed is 164; filtering first gives 176.
Changed: lowercase alias lookup; min() of the numbers; dedupe key is lowercased, trimmed company+title+normalized city (first post wins).
Added: search() (city alias match, case-insensitive title, newest first, id tie-break, deduped even with fresher_only=False), FastAPI GET /jobs and GET /, a small mobile-first page at /ui, 34 extra tests, requirements.txt, CI.
Live: https://eventbeep-jobfeedtask.onrender.com/ and /ui (Render free tier, so the first request after idle can take up to a minute).
Judgement call: that rule also drops ~69 posts with the same company/title/city that may be different jobs (231 of 325 kept). Matching only on URL would give ~206 freshers. I followed the dedupe docstring.
Not handled: "International" would count as "intern" (0 years) and "6 months" reads as 6 years. Neither is in the data.
Data quirk: titles can contradict experience (J002 "Senior Software Engineer" + "Fresher"). I trust the experience field.
Threw away: GET /cities, CORS and a database. Not needed for the task.
AI used: Claude Code. Prompts are in PROMPTS.md.
