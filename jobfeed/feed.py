"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from datetime import date

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _text(value):
    """Return value as a stripped string; None or non-strings become ''."""
    return value.strip() if isinstance(value, str) else ""


def normalize_city(city):
    c = _text(city)
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = _text(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            _text(j.get("company")).casefold(),
            _text(j.get("title")).casefold(),
            normalize_city(j.get("city")),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]


def _posted_date(job):
    """Sort key: the post's ISO date; missing or malformed dates sort as oldest."""
    try:
        return date.fromisoformat(_text(job.get("posted_on")))
    except ValueError:
        return date.min


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return cleaned jobs (deduped, city normalized) matching the filters, newest first.

    city:          exact match after normalization, so "bangalore" finds "Bengaluru".
    role_contains: case-insensitive substring of the title, so "analyst" finds "Data Analyst".
    fresher_only:  when True, keep only posts that accept 0-1 years of experience.
    Blank filters are ignored. The input list and its dicts are never modified.
    """
    jobs = [j for j in jobs if isinstance(j, dict)]
    results = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]

    if fresher_only:
        results = [j for j in results if is_fresher(j)]

    if _text(city):
        wanted = normalize_city(city)
        results = [j for j in results if j["city"] == wanted]

    needle = _text(role_contains).casefold()
    if needle:
        results = [j for j in results if needle in _text(j.get("title")).casefold()]

    return sorted(results, key=_posted_date, reverse=True)
