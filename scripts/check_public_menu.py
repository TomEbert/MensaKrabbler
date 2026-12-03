"""Check that the public menu covers the relevant Berlin lunch day."""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo


def check_menu(data, now):
    today = now.date()
    while today.weekday() >= 5:
        today += dt.timedelta(days=1)
    target = today.isoformat()
    generated = dt.datetime.fromisoformat(data["generated_at"])
    if generated.utcoffset() is None or generated > now + dt.timedelta(minutes=5):
        raise ValueError("Invalid generated_at timestamp")
    locations = data["locations"]
    for location_id in ("vaihingen", "central"):
        days = [
            day for location in locations if location["id"] == location_id
            for day in location["days"] if day["date"] == target
        ]
        if len(days) != 1:
            raise ValueError(f"{location_id}: expected one menu entry for {target}")
        day = days[0]
        meals = day["meals"]
        if not isinstance(meals, list) or not (
            (day["status"] == "open" and meals and all(
                isinstance(meal, dict) and isinstance(meal.get("name"), str)
                and meal["name"].strip() for meal in meals
            )) or (day["status"] == "closed" and not meals)
        ):
            raise ValueError(f"{location_id}: invalid menu for {target}")
    if now - generated > dt.timedelta(hours=36):
        print(f"::warning::Public menu covers {target}, but data is older than 36 hours.")
    print(f"Public menu covers {target} for both locations.")


if __name__ == "__main__":
    try:
        check_menu(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")),
                   dt.datetime.now(ZoneInfo("Europe/Berlin")))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"::error::Unusable public menu: {error}")
        sys.exit(1)
