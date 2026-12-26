"""MCP tools for the NEO Tracking & Threat Advisor."""

import logging
from datetime import date
from typing import Any

from utils.nasa_api import get_neo_feed, get_sentry_object

logger = logging.getLogger(__name__)


def check_asteroid_hazard(
    date_range: str
) -> dict[str, Any]:
    """
    Retrieve asteroid close approaches from NASA NeoWs.

    Accepts YYYY-MM-DD or YYYY-MM-DD to YYYY-MM-DD.
    """

    parts = date_range.split(" to ")

    if len(parts) not in (1, 2):
        raise ValueError(
            "Use YYYY-MM-DD or YYYY-MM-DD to YYYY-MM-DD."
        )

    try:
        start_date = date.fromisoformat(parts[0].strip())

        end_date = (
            date.fromisoformat(parts[1].strip())
            if len(parts) == 2
            else start_date
        )

    except ValueError as exc:
        raise ValueError(
            "Dates must use YYYY-MM-DD format."
        ) from exc

    if end_date < start_date:
        raise ValueError(
            "End date cannot be before start date."
        )

    if (end_date - start_date).days > 7:
        raise ValueError(
            "The date range cannot exceed seven days."
        )

    data = get_neo_feed(
        start_date.isoformat(),
        end_date.isoformat()
    )

    asteroids = []

    for objects in data.get(
        "near_earth_objects", {}
    ).values():

        for asteroid in objects:

            diameter = asteroid.get(
                "estimated_diameter", {}
            ).get("kilometers", {})

            for approach in asteroid.get(
                "close_approach_data", []
            ):

                asteroids.append({
                    "id": asteroid.get("id"),
                    "name": asteroid.get("name"),

                    "close_approach_date": approach.get(
                        "close_approach_date"
                    ),

                    "potentially_hazardous": asteroid.get(
                        "is_potentially_hazardous_asteroid",
                        False
                    ),

                    "estimated_diameter_km": {
                        "minimum": diameter.get(
                            "estimated_diameter_min"
                        ),
                        "maximum": diameter.get(
                            "estimated_diameter_max"
                        )
                    },

                    "relative_velocity_km_s": approach.get(
                        "relative_velocity", {}
                    ).get("kilometers_per_second"),

                    "miss_distance_km": approach.get(
                        "miss_distance", {}
                    ).get("kilometers")
                })

    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "count": len(asteroids),
        "asteroids": asteroids,
        "source": "NASA NeoWs"
    }


def calculate_impact_probability(
    asteroid_id: str
) -> dict[str, Any]:
    """
    Look up published impact-risk information
    from NASA/JPL CNEOS Sentry.
    """

    if not asteroid_id or not asteroid_id.strip():
        raise ValueError(
            "An asteroid ID or designation is required."
        )

    data = get_sentry_object(asteroid_id.strip())

    logger.info("Sentry response keys: %s", list(data.keys()))

    if "error" in data:
        result = {
            "asteroid_id": asteroid_id,
            "impact_risk_found": False,
            "message": (
                f"Sentry reported: {data['error']}. "
                "This does not establish zero impact probability."
            ),
            "source": "NASA/JPL CNEOS Sentry"
        }

        if "removed" in data:
            result["removed_from_sentry_at"] = data["removed"]

        return result

    summary = data.get("summary", {})

    if not summary:
        return {
            "asteroid_id": asteroid_id,
            "impact_risk_found": False,
            "message": (
                "No matching Sentry record was returned. "
                "This does not establish zero impact probability."
            ),
            "source": "NASA/JPL CNEOS Sentry"
        }

    return {
        "asteroid_id": summary.get("des", asteroid_id),
        "asteroid_name": summary.get("fullname"),
        "impact_risk_found": True,
        "impact_probability": summary.get("ip"),
        "potential_impacts": summary.get("n_imp"),
        "impact_energy_mt": summary.get("energy"),
        "raw_record": summary,
        "source": "NASA/JPL CNEOS Sentry"
    }


TOOL_DEFINITIONS = [
    {
        "name": "check_asteroid_hazard",
        "description": (
            "Retrieves NASA asteroid close approaches "
            "for a date or date range, including size, "
            "velocity, miss distance and hazard status."
        ),
        "function": check_asteroid_hazard
    },
    {
        "name": "calculate_impact_probability",
        "description": (
            "Looks up published asteroid impact-risk "
            "information from NASA/JPL CNEOS Sentry."
        ),
        "function": calculate_impact_probability
    }
]

# Version 2 tools. The original two tools above remain unchanged.
from utils.asteroid_service import (
    get_asteroid_details as _get_asteroid_details,
    get_monitoring_status as _get_monitoring_status,
    get_upcoming_approaches as _get_upcoming_approaches,
)


def get_asteroid_details(asteroid_id: str) -> dict[str, Any]:
    """Retrieve the full NASA NeoWs record for one asteroid ID."""
    return _get_asteroid_details(asteroid_id)


def get_upcoming_approaches(days: int = 7) -> dict[str, Any]:
    """Retrieve NASA NeoWs close approaches over the next one to seven days."""
    return _get_upcoming_approaches(days)


def get_monitoring_status() -> dict[str, Any]:
    """Summarise today's asteroid monitoring data for the application."""
    return _get_monitoring_status()


TOOL_DEFINITIONS.extend([
    {
        "name": "get_asteroid_details",
        "description": "Retrieve the full NASA NeoWs record for one asteroid ID.",
        "function": get_asteroid_details,
    },
    {
        "name": "get_upcoming_approaches",
        "description": "Retrieve asteroid close approaches over the next one to seven days.",
        "function": get_upcoming_approaches,
    },
    {
        "name": "get_monitoring_status",
        "description": "Summarise today's NASA NeoWs data into an application monitoring status.",
        "function": get_monitoring_status,
    },
])
