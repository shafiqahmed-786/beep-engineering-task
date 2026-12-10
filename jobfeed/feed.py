"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from datetime import date, datetime
from pathlib import Path

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

_DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def load(path=None):
    """Load jobs from ``path``, or the bundled data/jobs.json by default.

    The default is resolved relative to this file, so it works whatever
    directory the server or tests are started from.
    """
    with open(path or _DEFAULT_DATA, encoding="utf-8") as f:
        return json.load(f)


def _clean(value):
    """Case-folded, whitespace-collapsed text for comparisons."""
    return " ".join(str(value or "").casefold().split())


def normalize_city(city):
    """Return the canonical city name, ignoring case and extra spaces."""
    cleaned = _clean(city)
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned, cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = _clean(experience)
    if "fresher" in e or "intern" in e:
        return 0
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", e)]
    if not nums:
        return None
    lowest = min(nums)
    return int(lowest) if lowest.is_integer() else lowest


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).

    Comparison ignores case and extra whitespace, and the city is
    normalised first, so "bangalore" and "Bengaluru" collide. The URL is
    not part of a post's identity, so tracking parameters such as
    ``?utm_source=feed`` can never make the same post look different.
    The first occurrence is kept.
    """
    seen, out = set(), []
    for j in jobs:
        k = (
            _clean(j.get("company")),
            _clean(j.get("title")),
            _clean(normalize_city(j.get("city"))),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def _posted_key(job):
    """Sort key for posted_on; missing or unparsable dates sort last."""
    raw = str(job.get("posted_on") or "").strip()
    if not raw:
        return datetime.min
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        pass
    try:
        d = date.fromisoformat(raw[:10])
        return datetime(d.year, d.month, d.day)
    except ValueError:
        return datetime.min


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and/or title text, deduplicated, newest first.

    ``city`` is matched after normalisation, so aliases and any casing
    work ("bangalore", "BANGALORE" and "Bengaluru" are the same filter).
    ``role_contains`` is a case-insensitive substring match on the title.
    Empty or whitespace-only filters are ignored. Returned records are
    copies with normalised city names; the input is not mutated.
    """
    wanted_city = normalize_city(city) if _clean(city) else None
    wanted_role = _clean(role_contains)

    results = []
    for job in jobs:
        if fresher_only and not is_fresher(job):
            continue
        if wanted_city and normalize_city(job.get("city")) != wanted_city:
            continue
        if wanted_role and wanted_role not in _clean(job.get("title")):
            continue
        results.append(job)

    # Sort before deduping so that, of duplicate posts, the newest
    # listing is the one kept. The sort is stable, so equal dates keep
    # their input order.
    results.sort(key=_posted_key, reverse=True)
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(results)]


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j.get("city")))
        for j in dedupe([j for j in jobs if is_fresher(j)])
    ]
