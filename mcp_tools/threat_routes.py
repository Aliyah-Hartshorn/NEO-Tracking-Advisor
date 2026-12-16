"""REST endpoints for the NEO Tracking & Threat Advisor.

  GET  /api/threats/current  - today's asteroid close approaches (NASA NeoWs)
  POST /api/webhook/alert    - receive and acknowledge an asteroid alert
"""

from datetime import date
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from utils.nasa_api import get_neo_feed

router = APIRouter(prefix="/api", tags=["asteroid-rest-api"])


class AlertPayload(BaseModel):
    """Asteroid alert information sent to the webhook."""

    asteroid_id: str
    message: str
    potentially_hazardous: bool
    miss_distance_km: float


@router.get("/threats/current")
def get_current_threats() -> dict[str, Any]:
    """Return asteroid close-approach information for the current date."""

    today = date.today().isoformat()

    try:
        data = get_neo_feed(today, today)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    asteroids = []

    for objects in data.get("near_earth_objects", {}).values():
        for asteroid in objects:
            diameter_km = asteroid.get(
                "estimated_diameter", {}
            ).get("kilometers", {})

            for approach in asteroid.get("close_approach_data", []):
                asteroids.append({
                    "id": asteroid.get("id"),
                    "name": asteroid.get("name"),
                    "close_approach_date": approach.get(
                        "close_approach_date"
                    ),
                    "potentially_hazardous": asteroid.get(
                        "is_potentially_hazardous_asteroid", False
                    ),
                    "estimated_diameter_km": {
                        "minimum": diameter_km.get("estimated_diameter_min"),
                        "maximum": diameter_km.get("estimated_diameter_max"),
                    },
                    "relative_velocity_km_s": approach.get(
                        "relative_velocity", {}
                    ).get("kilometers_per_second"),
                    "miss_distance_km": approach.get(
                        "miss_distance", {}
                    ).get("kilometers"),
                })

    return {
        "start_date": today,
        "end_date": today,
        "count": len(asteroids),
        "asteroids": asteroids,
        "source": "NASA NeoWs",
    }


@router.post("/webhook/alert")
def receive_alert(alert: AlertPayload) -> dict[str, Any]:
    """Receive and acknowledge an asteroid alert."""

    return {
        "status": "received",
        "alert": alert.model_dump(),
        "message": (
            "Alert payload received. No external notification "
            "was sent by this endpoint."
        ),
    }