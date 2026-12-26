"""Shared asteroid-data and monitoring helpers for Version 2."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from utils.nasa_api import get_neo, get_neo_feed

LUNAR_DISTANCE_KM = 384400.0


def flatten_neo_feed(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert the NASA NeoWs feed into a consistent list of approaches."""
    results: list[dict[str, Any]] = []
    for objects in data.get("near_earth_objects", {}).values():
        for asteroid in objects:
            diameter = asteroid.get("estimated_diameter", {}).get("kilometers", {})
            for approach in asteroid.get("close_approach_data", []):
                miss_distance = approach.get("miss_distance", {}).get("kilometers")
                results.append({
                    "id": asteroid.get("id"),
                    "name": asteroid.get("name"),
                    "designation": asteroid.get("designation"),
                    "close_approach_date": approach.get("close_approach_date"),
                    "potentially_hazardous": asteroid.get("is_potentially_hazardous_asteroid", False),
                    "estimated_diameter_km": {
                        "minimum": diameter.get("estimated_diameter_min"),
                        "maximum": diameter.get("estimated_diameter_max"),
                    },
                    "relative_velocity_km_s": approach.get("relative_velocity", {}).get("kilometers_per_second"),
                    "miss_distance_km": miss_distance,
                    "orbiting_body": approach.get("orbiting_body"),
                })
    results.sort(key=lambda item: float(item["miss_distance_km"]) if item.get("miss_distance_km") is not None else float("inf"))
    return results


def get_approaches(start: date, end: date) -> dict[str, Any]:
    """Fetch and normalize NeoWs approaches for a maximum seven-day window."""
    if end < start:
        raise ValueError("End date cannot be before start date.")
    if (end - start).days > 7:
        raise ValueError("The date range cannot exceed seven days.")
    payload = get_neo_feed(start.isoformat(), end.isoformat())
    asteroids = flatten_neo_feed(payload)
    return {
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "count": len(asteroids),
        "asteroids": asteroids,
        "source": "NASA NeoWs",
    }


def get_asteroid_details(asteroid_id: str) -> dict[str, Any]:
    """Fetch details for one asteroid from NASA NeoWs."""
    if not asteroid_id or not asteroid_id.strip():
        raise ValueError("An asteroid ID is required.")
    data = get_neo(asteroid_id.strip())
    return {"asteroid": data, "source": "NASA NeoWs"}


def get_monitoring_status() -> dict[str, Any]:
    """Return a simple application-defined status from today's NeoWs feed."""
    today = date.today()
    result = get_approaches(today, today)
    asteroids = result["asteroids"]
    hazardous = [item for item in asteroids if item.get("potentially_hazardous")]
    nearest = asteroids[0] if asteroids else None
    # This is an application display state, not a NASA risk classification.
    status = "attention" if hazardous else "normal"
    return {
        "status": status,
        "checked_at": today.isoformat(),
        "asteroid_count": len(asteroids),
        "potentially_hazardous_count": len(hazardous),
        "nearest_approach": nearest,
        "status_source": "Application-defined summary of NASA NeoWs data",
        "note": "Potentially hazardous classification does not mean an impact is predicted.",
    }


def get_upcoming_approaches(days: int = 7) -> dict[str, Any]:
    """Return close approaches for today through the requested number of days."""
    if not 1 <= days <= 7:
        raise ValueError("days must be between 1 and 7.")
    start = date.today()
    end = start + timedelta(days=days - 1)
    return get_approaches(start, end)
