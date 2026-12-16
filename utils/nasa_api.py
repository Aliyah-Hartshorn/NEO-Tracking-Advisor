"""API helpers for NASA NeoWs and NASA/JPL CNEOS Sentry."""

import os
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()

NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")
NEOWS_BASE_URL = "https://api.nasa.gov/neo/rest/v1"
SENTRY_API_URL = "https://ssd-api.jpl.nasa.gov/sentry.api"
REQUEST_TIMEOUT = 20.0


def get_json(
    url: str,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Send an HTTP GET request and return its JSON response."""

    try:
        response = httpx.get(
            url, params=params, timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"API returned HTTP {exc.response.status_code}: "
            f"{exc.response.text[:300]}"
        ) from exc

    except httpx.RequestError as exc:
        raise RuntimeError(
            f"Unable to contact API: {exc}"
        ) from exc

    except ValueError as exc:
        raise RuntimeError(
            "The API returned invalid JSON."
        ) from exc


def get_neo_feed(
    start_date: str,
    end_date: str,
) -> dict[str, Any]:
    """Retrieve asteroid close-approach data from NASA NeoWs."""

    return get_json(
        f"{NEOWS_BASE_URL}/feed",
        {
            "start_date": start_date,
            "end_date": end_date,
            "api_key": NASA_API_KEY,
        },
    )


def get_neo(asteroid_id: str) -> dict[str, Any]:
    """Retrieve details about a single asteroid."""

    return get_json(
        f"{NEOWS_BASE_URL}/neo/{asteroid_id}",
        {"api_key": NASA_API_KEY},
    )


def get_sentry_object(
    designation: str,
) -> dict[str, Any]:
    """Retrieve published impact-risk data from CNEOS Sentry."""

    return get_json(
        SENTRY_API_URL,
        {"des": designation},
    )