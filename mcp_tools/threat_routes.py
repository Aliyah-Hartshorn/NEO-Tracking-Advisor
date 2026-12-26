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

# Version 2 REST endpoints. Existing routes above are retained.
from datetime import timedelta
from utils.asteroid_service import (
    get_approaches as _get_approaches,
    get_asteroid_details as _get_asteroid_details,
    get_monitoring_status as _get_monitoring_status,
    get_upcoming_approaches as _get_upcoming_approaches,
)


@router.get("/asteroids/closest")
def get_closest_asteroids() -> dict[str, Any]:
    """Return today's approaches ordered by miss distance."""
    today = date.today()
    try:
        result = _get_approaches(today, today)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return result


@router.get("/asteroids/hazardous")
def get_hazardous_asteroids() -> dict[str, Any]:
    """Return today's asteroids flagged as potentially hazardous by NeoWs."""
    try:
        result = _get_upcoming_approaches(1)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    hazardous = [item for item in result["asteroids"] if item.get("potentially_hazardous")]
    return {
        "start_date": result["start_date"],
        "end_date": result["end_date"],
        "count": len(hazardous),
        "asteroids": hazardous,
        "source": result["source"],
        "note": "Potentially hazardous classification does not mean an impact is predicted.",
    }


@router.get("/asteroids/{asteroid_id}")
def asteroid_details(asteroid_id: str) -> dict[str, Any]:
    """Return the full NASA NeoWs record for one asteroid."""
    try:
        return _get_asteroid_details(asteroid_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/monitoring/status")
def monitoring_status() -> dict[str, Any]:
    """Return the application's monitoring summary for today."""
    try:
        return _get_monitoring_status()
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/device/status")
def device_status() -> dict[str, Any]:
    """Return data the Raspberry Pi client can use to select a display state."""
    try:
        monitoring = _get_monitoring_status()
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    display_states = {
        "normal": {"colour": "green", "message": "MONITORING NORMAL"},
        "attention": {"colour": "yellow", "message": "CHECK ASTEROID DATA"},
    }
    display = display_states.get(monitoring["status"], {
        "colour": "blue", "message": "STATUS UNAVAILABLE"
    })
    return {
        "device": "raspberry-pi-glowbit-client",
        "monitoring": monitoring,
        "display": display,
        "display_status_is_application_defined": True,
    }
