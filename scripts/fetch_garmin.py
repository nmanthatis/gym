"""Pull activity start times and durations from the Garmin Connect Personal API.

Writes data/clean/garmin.csv (date, start_time, duration_min, type) and a one-line status file.

- Needs a personal API key in the environment variable GARMIN_PERSONAL_API_KEY. Create one at
  https://connect.garmin.com/app/settings/personalApiToken . Without a key this step is skipped.
- Read-only. Only the date, local start time, duration and activity type are kept. Heart rate,
  calories, activity names and locations are never stored.
- A failure here is reported and never stops the build.

The calls follow Garmin's own client (github.com/garmin/connect-personal-api-python, Apache-2.0):
the key is exchanged for a 24-hour bearer token, then activities are read with the search endpoint.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "clean" / "garmin.csv"
STATUS = ROOT / "data" / "raw" / "garmin_status.txt"
EXERCISES = ROOT / "data" / "clean" / "exercises.csv"

KEY_ENV = "GARMIN_PERSONAL_API_KEY"
BASE = "https://personal.connectapi.garmin.com"
TOKEN_PATH = "/personalapitoken-service/personal-api/personal-api-key/token"
SEARCH_PATH = "/activitylist-service/activities/search/activities"
AGENT = "gym-dashboard/1.0"
PAGE = 50
MAX_PAGES = 80
# Garmin activity types that count as a gym session. The run prints the types it saw, so this
# can be widened if a session was recorded under another type.
GYM_ACTIVITY_TYPES = {"strength_training"}


def _call(path: str, headers: dict, params: dict | None = None, post: bool = False) -> bytes:
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, data=b"" if post else None, method="POST" if post else "GET",
                                 headers={"User-Agent": AGENT, **headers})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def _first_date() -> str:
    """Start of the log, so the request covers every logged session (falls back to one year)."""
    if EXERCISES.exists() and EXERCISES.stat().st_size:
        with EXERCISES.open(newline="", encoding="utf-8") as f:
            dates = [r["date"] for r in csv.DictReader(f)]
        if dates:
            return min(dates)
    return (date.today() - timedelta(days=365)).isoformat()


def _rows(payload) -> list[dict]:
    if isinstance(payload, list):
        return [a for a in payload if isinstance(a, dict)]
    if isinstance(payload, dict):
        for v in payload.values():
            if isinstance(v, list):
                return [a for a in v if isinstance(a, dict)]
    return []


def _parse(a: dict) -> dict | None:
    t = a.get("activityType")
    kind = (t.get("typeKey") if isinstance(t, dict) else t) or ""
    m = re.match(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})", str(a.get("startTimeLocal") or ""))
    seconds = next((a[k] for k in ("duration", "elapsedDuration", "movingDuration")
                    if isinstance(a.get(k), (int, float)) and a[k] > 0), None)
    if not m or seconds is None:
        return None
    if seconds > 200_000:          # milliseconds
        seconds /= 1000
    return {"date": m.group(1), "start_time": m.group(2), "duration_min": round(seconds / 60, 1), "type": str(kind)}


def _status(text: str) -> None:
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    STATUS.write_text(text + "\n", encoding="utf-8")
    print("garmin:", text)


def main() -> int:
    key = (os.environ.get(KEY_ENV) or "").strip()
    if not key:
        _status("skipped: no key")
        return 0
    try:
        token = _call(TOKEN_PATH, {"Accept": "*/*", "Authorization": f"ApiKey {key}"}, post=True).decode().strip()
        headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
        start, end = _first_date(), date.today().isoformat()
        raw: list[dict] = []
        for page in range(MAX_PAGES):
            body = _call(SEARCH_PATH, headers, {"start": len(raw), "limit": PAGE, "startDate": start, "endDate": end})
            batch = _rows(json.loads(body)) if body else []
            if not batch:
                break
            raw.extend(batch)
    except urllib.error.HTTPError as e:
        # the response body is deliberately not printed
        hint = " (key missing, wrong or expired)" if e.code in (401, 403) else ""
        _status(f"error: HTTP {e.code}{hint}")
        return 0
    except Exception as e:  # network trouble, unexpected response shape ...
        _status(f"error: {type(e).__name__}")
        return 0

    parsed = [r for r in (_parse(a) for a in raw) if r]
    # only gym sessions are written: the cleaned tables are published next to the page
    rows = [r for r in parsed if r["type"] in GYM_ACTIVITY_TYPES]
    rows.sort(key=lambda r: (r["date"], r["start_time"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date", "start_time", "duration_min", "type"])
        w.writeheader()
        w.writerows(rows)

    # diagnostics: counts and field names only, never values
    print(f"garmin: asked {start} .. {end}, got {len(raw)} activities, kept {len(rows)} gym sessions")
    if parsed:
        dates = sorted(r["date"] for r in parsed)
        print(f"garmin: activity dates {dates[0]} .. {dates[-1]}; types {dict(Counter(r['type'] for r in parsed).most_common(8))}")
    if raw:
        print("garmin: fields in a record:", ", ".join(sorted(raw[0].keys())))
    _status(f"ok: {len(rows)} activities")
    return 0


if __name__ == "__main__":
    sys.exit(main())
