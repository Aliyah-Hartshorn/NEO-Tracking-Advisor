"""Offline tests for Version 2 helper functions."""

from utils.asteroid_service import flatten_neo_feed
from raspberry_pi.neo_glowbit_client import format_display_message


def test_flatten_neo_feed_orders_by_miss_distance():
    payload = {
        "near_earth_objects": {
            "2026-12-16": [
                {
                    "id": "2", "name": "Far object",
                    "is_potentially_hazardous_asteroid": False,
                    "estimated_diameter": {"kilometers": {}},
                    "close_approach_data": [{
                        "close_approach_date": "2026-12-16",
                        "miss_distance": {"kilometers": "900000"},
                    }],
                },
                {
                    "id": "1", "name": "Near object",
                    "is_potentially_hazardous_asteroid": True,
                    "estimated_diameter": {"kilometers": {}},
                    "close_approach_data": [{
                        "close_approach_date": "2026-12-16",
                        "miss_distance": {"kilometers": "100000"},
                    }],
                },
            ]
        }
    }
    result = flatten_neo_feed(payload)
    assert [item["id"] for item in result] == ["1", "2"]


def test_format_display_message_uses_nearest_approach():
    payload = {
        "display": {"colour": "yellow", "message": "CHECK DATA"},
        "monitoring": {"nearest_approach": {
            "name": "Example asteroid", "miss_distance_km": "12345"
        }},
    }
    colour, message = format_display_message(payload)
    assert colour == "yellow"
    assert "Example asteroid" in message
    assert "12,345 km" in message


def test_format_display_message_handles_no_approach():
    colour, message = format_display_message({
        "display": {"colour": "blue", "message": "NO DATA"},
        "monitoring": {"nearest_approach": None},
    })
    assert colour == "blue"
    assert message == "NO DATA"
