"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    # A relative path is tried as given, then from the repo root, so this works from any folder.
    if not os.path.isabs(path) and not os.path.exists(path):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), path)
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = (city or "").strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city, ignoring
    case, extra spaces and city aliases. The first one is kept, order is preserved."""
    seen, out = set(), []
    for j in jobs:
        key = ((j.get("company") or "").strip().lower(), (j.get("title") or "").strip().lower(),
               normalize_city(j.get("city")))
        if key not in seen:
            seen.add(key)
            out.append(j)
    return out

def fresher_feed(jobs):
    """Fresher posts only, with cities normalized. Duplicates are removed first
    (see dedupe), so a post that repeats an earlier company/title/city is dropped."""
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, filtered jobs, newest first (ties broken by id). Input is not mutated.

    - Posts are deduped first (as in fresher_feed), then fresher_only=True keeps
      fresher posts only; each result's city is normalized.
    - city matches after normalizing both sides ("bangalore" finds Bengaluru posts).
    - role_contains is a case-insensitive substring of the title; blank = no filter.
    """
    want_city = normalize_city(city) if city and city.strip() else None
    q = (role_contains or "").strip().lower()
    out = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        c = normalize_city(j.get("city"))
        if want_city and c != want_city:
            continue
        if q and q not in (j.get("title") or "").lower():
            continue
        out.append(dict(j, city=c))
    out.sort(key=lambda j: str(j.get("id", "")))                        # tie-break: id ascending
    out.sort(key=lambda j: j.get("posted_on") or "", reverse=True)   # newest first (stable)
    return out
