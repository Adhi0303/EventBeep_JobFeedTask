"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _canonical_url(url):
    """URL without query string, fragment or trailing slash (drops ?utm_source=... etc.)."""
    return re.split(r"[?#]", url or "", maxsplit=1)[0].rstrip("/").lower()

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (ignoring
    case and city aliases), or the same URL once tracking params are removed."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        key = (j["company"].strip().lower(), j["title"].strip().lower(), normalize_city(j["city"]))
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
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]
