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

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].lower(), j["title"].lower(), j["city"].lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city, title substring, and optional fresher-only rule.

    Returns a new list (does not mutate ``jobs``). Matching is case-insensitive
    for city (via normalize_city) and role_contains (against ``title``).
    Results are sorted newest-first by ``posted_on``.
    """
    city_filter = city.strip() if isinstance(city, str) and city.strip() else None
    role_filter = (
        role_contains.strip().lower()
        if isinstance(role_contains, str) and role_contains.strip()
        else None
    )
    city_norm = normalize_city(city_filter) if city_filter is not None else None

    out = []
    for j in jobs:
        if fresher_only:
            exp = j.get("experience")
            if not isinstance(exp, str) or not is_fresher(j):
                continue
        if city_norm is not None:
            job_city = j.get("city")
            if not isinstance(job_city, str) or normalize_city(job_city) != city_norm:
                continue
        if role_filter is not None:
            title = j.get("title")
            if not isinstance(title, str) or role_filter not in title.lower():
                continue
        out.append(dict(j))

    out.sort(key=lambda job: job.get("posted_on") or "", reverse=True)
    return out
