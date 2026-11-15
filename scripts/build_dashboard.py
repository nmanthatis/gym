"""Render dashboard/index.html from the cleaned tables (embeds the data as JSON)."""
from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
TEMPLATE = ROOT / "dashboard" / "template.html"
OUT = ROOT / "dashboard" / "index.html"
BODY = ROOT / "config" / "body_paths.json"
MUSCLES = ROOT / "config" / "exercise_muscles.csv"
GARMIN_STATUS = ROOT / "data" / "raw" / "garmin_status.txt"


def read(name: str) -> list[dict]:
    p = CLEAN / name
    if not p.exists() or p.stat().st_size == 0:
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(s: str):
    return float(s) if s not in ("", None) else None


def main() -> int:
    exercises = read("exercises.csv")
    sets = read("sets.csv")
    cardio = read("cardio.csv")
    bodyweight = read("bodyweight.csv")
    anomalies = read("anomalies.csv")
    with MUSCLES.open(newline="", encoding="utf-8") as f:
        muscles = list(csv.DictReader(f))

    # Garmin: one entry per day with a recorded strength activity (total minutes, earliest start)
    garmin_days: dict[str, dict] = {}
    for g in read("garmin.csv"):
        day =garmin_days.setdefault(g["date"], {"d": g["date"], "start": g["start_time"], "min": 0.0})
        day["min"] = round(day["min"] + float(g["duration_min"]), 1)
        day["start"] = min(day["start"], g["start_time"])
    garmin_status = GARMIN_STATUS.read_text(encoding="utf-8").strip() if GARMIN_STATUS.exists() else "skipped: no key"

    ex_rows = [{
        "d": e["date"], "ex": e["exercise"], "g": e["group"], "m": e["measure"],
        "n": int(e["sets"]), "vol": num(e["volume_lb"]), "bw": num(e["best_weight_lb"]),
        "br": num(e["best_reps"]), "e1": num(e["est_1rm_lb"]), "notes": e["notes"], "flags": e["flags"],
    } for e in exercises]
    set_rows = [{
        "d": s["date"], "ex": s["exercise"], "k": int(s["set_no"]), "w": num(s["weight_lb"]),
        "r": num(s["reps"]), "bwt": s["bodyweight"] == "1", "dflt": s["reps_defaulted"] == "1",
        "wu": s["warmup"] == "1",
    } for s in sets]
    payload = {
        "generated": date.today().isoformat(),
        "exercises": ex_rows,
        "sets": set_rows,
        "cardio": [{"d": c["date"], "ex": c["exercise"], "raw": c["raw_values"], "notes": c["notes"]} for c in cardio],
        "bodyweight": [{"d": b["date"], "lb": num(b["bodyweight_lb"])} for b in bodyweight],
        "anomalies": len(anomalies),
        "garmin": {"status": garmin_status, "sessions": [garmin_days[d] for d in sorted(garmin_days)]},
        # exercise -> muscles it trains: p = primary (a full set each), s = secondary (half a set each)
        "muscles": {m["exercise"]: {"p": [x for x in m["primary"].split(";") if x],
                                    "s": [x for x in (m["secondary"] or "").split(";") if x]} for m in muscles},
    }
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/null", json.dumps(payload, separators=(",", ":")))
    # body outline and muscle paths for the muscle map (from react-native-body-highlighter, MIT)
    html = html.replace("/*__BODY__*/null", BODY.read_text(encoding="utf-8").strip())
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
