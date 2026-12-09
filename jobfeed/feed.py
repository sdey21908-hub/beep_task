"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

# Keys are lowercase: lookups are done on the lowercased city.
CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

TRACKING_PARAMS = {"fbclid", "gclid", "ref", "source"}


def load(path=DEFAULT_PATH):
    with open(path) as f:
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
    # "0-2 yrs" -> 0, "1-3 years" -> 1, "5+ years" -> 5: the FIRST number is the minimum.
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _clean_url(url):
    """Lowercase host, drop #fragment, utm_*/click-id params and a trailing slash."""
    parts = urlsplit((url or "").strip())
    query = [(k, v) for k, v in parse_qsl(parts.query)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return (parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(query))


def _dedupe_key(job):
    return (
        (job.get("company") or "").strip().lower(),
        (job.get("title") or "").strip().lower(),
        normalize_city(job.get("city")).lower(),
        _clean_url(job.get("url")),
    )


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, same link ignoring
    case and tracking params). First listing wins, order is kept."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, filter and return jobs, newest first.

    city           -- case-insensitive, alias-aware ("bangalore" finds Bengaluru). None/"" = any.
    role_contains  -- case-insensitive substring of the job title. None/"" = any.
    fresher_only   -- keep only posts that accept 0-1 years (default True).
    """
    wanted_city = normalize_city(city).lower() if city and city.strip() else None
    needle = role_contains.strip().lower() if role_contains and role_contains.strip() else None

    out = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        job = dict(j, city=normalize_city(j.get("city")))
        if wanted_city and job["city"].lower() != wanted_city:
            continue
        if needle and needle not in (job.get("title") or "").lower():
            continue
        out.append(job)
    # ISO dates (YYYY-MM-DD) sort correctly as strings; sort is stable so ties keep file order.
    out.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return out
