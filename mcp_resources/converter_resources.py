"""MCP resources for the NEO Tracking & Threat Advisor."""

from datetime import date
from typing import Any

from utils.nasa_api import get_neo_feed


def get_closest_asteroids_today() -> dict[str, Any]:
    """Return today's asteroid close approaches ordered by distance."""

    today = date.today().isoformat()
    data = get_neo_feed(today, today)

    asteroids = []

    for objects in data.get("near_earth_objects", {}).values():
        for asteroid in objects:
            for approach in asteroid.get("close_approach_data", []):
                miss_distance = approach.get(
                    "miss_distance", {}
                ).get("kilometers")

                asteroids.append({
                    "id": asteroid.get("id"),
                    "name": asteroid.get("name"),
                    "close_approach_date": approach.get(
                        "close_approach_date"
                    ),
                    "potentially_hazardous": asteroid.get(
                        "is_potentially_hazardous_asteroid",
                        False,
                    ),
                    "miss_distance_km": miss_distance,
                })

    return {
        "date": today,
        "count": len(asteroids),
        "asteroids": asteroids,
        "source": "NASA NeoWs",
    }


def get_hazardous_asteroids_today() -> dict[str, Any]:
    """Return today's asteroids flagged as potentially hazardous."""

    result = get_closest_asteroids_today()

    hazardous = [
        asteroid
        for asteroid in result["asteroids"]
        if asteroid["potentially_hazardous"]
    ]

    return {
        "date": result["date"],
        "count": len(hazardous),
        "asteroids": hazardous,
        "source": result["source"],
        "note": (
            "The potentially hazardous classification does not "
            "mean an asteroid is predicted to impact Earth."
        ),
    }


RESOURCE_DEFINITIONS = [
    {
        "uri": "space://asteroids/closest-today",
        "name": "Closest Asteroids Today",
        "description": (
            "Asteroid close approaches for today's date, "
            "ordered by miss distance."
        ),
        "function": get_closest_asteroids_today,
    },
    {
        "uri": "space://asteroids/hazardous",
        "name": "Potentially Hazardous Asteroids Today",
        "description": (
            "Today's asteroids flagged as potentially hazardous "
            "by NASA NeoWs."
        ),
        "function": get_hazardous_asteroids_today,
    },
]