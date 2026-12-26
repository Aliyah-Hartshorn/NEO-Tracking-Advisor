"""Poll the Version 2 REST API and prepare GlowBit display messages.

Run this on the Raspberry Pi. Without --hardware, it runs in console mode so
API integration can be tested before the GlowBit Matrix is connected.
"""

from __future__ import annotations

import argparse
import logging
import os
import time
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("neo_glowbit_client")


def fetch_device_status(api_url: str, timeout: float = 10.0) -> dict[str, Any]:
    """Fetch the display status from the deployed or local REST API."""
    url = f"{api_url.rstrip('/')}/api/device/status"
    try:
        response = httpx.get(url, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise RuntimeError(f"Unable to retrieve device status: {exc}") from exc


def format_display_message(payload: dict[str, Any]) -> tuple[str, str]:
    """Return a display colour and short scrolling message."""
    display = payload.get("display", {})
    monitoring = payload.get("monitoring", {})
    colour = str(display.get("colour", "blue")).lower()
    nearest = monitoring.get("nearest_approach") or {}
    if nearest:
        name = nearest.get("name") or nearest.get("id") or "Unknown asteroid"
        distance = nearest.get("miss_distance_km")
        if distance is not None:
            message = f"{name} - miss distance {float(distance):,.0f} km"
        else:
            message = f"Nearest approach: {name}"
    else:
        message = str(display.get("message", "NO APPROACH DATA"))
    return colour, message[:180]


class ConsoleDisplay:
    """Safe fallback display used when GlowBit hardware is not connected."""
    def show(self, colour: str, message: str) -> None:
        logger.info("DISPLAY [%s]: %s", colour.upper(), message)


def build_display(use_hardware: bool = False) -> Any:
    """Create the display adapter. Hardware driver is intentionally optional.

    The exact GlowBit Python driver/API varies by board and library release.
    Keep this adapter isolated and configure it after confirming the installed
    Pimoroni driver for the specific Matrix revision.
    """
    if not use_hardware:
        return ConsoleDisplay()
    try:
        from .glowbit_adapter import GlowBitDisplay  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "GlowBit hardware mode was requested, but raspberry_pi/glowbit_adapter.py "
            "is not configured. Test with console mode until the exact Matrix driver is installed."
        ) from exc
    return GlowBitDisplay()


def run(api_url: str, interval: int, use_hardware: bool = False) -> None:
    display = build_display(use_hardware)
    while True:
        try:
            payload = fetch_device_status(api_url)
            colour, message = format_display_message(payload)
            display.show(colour, message)
        except Exception as exc:  # Keep the monitoring loop alive after transient failures.
            logger.exception("Monitoring update failed: %s", exc)
            display.show("blue", "API CONNECTION ERROR")
        time.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser(description="NEO Raspberry Pi / GlowBit client")
    parser.add_argument("--api-url", default=os.getenv("NEO_API_URL", "http://127.0.0.1:8000"))
    parser.add_argument("--interval", type=int, default=int(os.getenv("POLL_INTERVAL_SECONDS", "300")))
    parser.add_argument("--hardware", action="store_true", help="Use the configured GlowBit hardware adapter")
    args = parser.parse_args()
    if args.interval < 10:
        parser.error("--interval must be at least 10 seconds.")
    run(args.api_url, args.interval, args.hardware)


if __name__ == "__main__":
    main()
