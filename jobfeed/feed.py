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

def _canonical_url(url):
    """URL without query string, fragment or trailing slash (drops ?utm_source=... etc.)."""
    return re.split(r"[?#]", url or "", maxsplit=1)[0].rstrip("/").lower()

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (ignoring
    case and city aliases), or the same URL once tracking params are removed."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        key = ((j.get("company") or "").strip().lower(), (j.get("title") or "").strip().lower(), normalize_city(j.get("city")))
        url = _canonical_url(j.get("url"))
        if key in seen_keys or (url and url in seen_urls):
            continue
        seen_keys.add(key)
        if url:
            seen_urls.add(url)
        out.append(j)
    return out

def fresher_feed(jobs):
    """Fresher posts only, deduped, with cities normalized. Filter first, then
    dedupe, so a senior post can't hide a fresher post with the same key."""
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, filtered jobs, newest first (ties broken by id). Input is not mutated.

    - fresher_only=True keeps fresher posts only; either way posts are deduped
      and each result's city is normalized.
    - city matches after normalizing both sides ("bangalore" finds Bengaluru posts).
    - role_contains is a case-insensitive substring of the title; blank = no filter.
    """
    pool = [j for j in jobs if is_fresher(j)] if fresher_only else list(jobs)
    want_city = normalize_city(city) if city and city.strip() else None
    q = (role_contains or "").strip().lower()
    out = []
    for j in dedupe(pool):
        c = normalize_city(j.get("city"))
        if want_city and c != want_city:
            continue
        if q and q not in (j.get("title") or "").lower():
            continue
        out.append(dict(j, city=c))
    out.sort(key=lambda j: j.get("id") or "")                        # tie-break: id ascending
    out.sort(key=lambda j: j.get("posted_on") or "", reverse=True)   # newest first (stable)
    return out
