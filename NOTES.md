What broke: normalize_city looked up aliases without lowercasing; min_years took the largest number ("0-2 yrs" became 2); dedupe was case-sensitive and ignored city aliases and ?utm_source URLs.
Also broke, no test caught it: fresher_feed deduped before filtering, so senior posts hid fresher ones. The feed went from 164 to 176 posts.
Changed: lowercase alias lookup; min() of the numbers; dedupe key is lowercased company+title+normalized city, or the URL without query/fragment; filter first, then dedupe.
Added: search() (city alias match, case-insensitive title, newest first, id tie-break, deduped even with fresher_only=False), FastAPI GET /jobs and GET /, a small mobile-first page at /ui, 30 extra tests, requirements.txt, CI.
Live: https://eventbeep-jobfeedtask.onrender.com/ and /ui (Render free tier, so the first request after idle can take up to a minute).
Judgement call: the key rule also drops ~69 posts with the same company/title/city that may be different jobs (231 of 325 kept). URL-only matching would give ~206 freshers. I followed the dedupe docstring.
Not handled: "International" would count as "intern" (0 years) and "6 months" reads as 6 years. Neither is in the data.
Data quirk: titles can contradict experience (J002 "Senior Software Engineer" + "Fresher"). I trust the experience field.
Threw away: GET /cities, CORS and a database. Not needed for the task.
AI used: Claude Code. Prompts are in PROMPTS.md.
