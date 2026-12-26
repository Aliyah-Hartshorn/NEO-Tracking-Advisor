from __future__ import annotations

import json
import os
import time
from typing import Any

from dotenv import load_dotenv
from fastmcp import Client
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8000/mcp"
)

# Available asteroid tools.
ASTEROID_TOOLS = {
    "check_asteroid_hazard",
    "calculate_impact_probability",
    "get_asteroid_details",
    "get_upcoming_approaches",
    "get_monitoring_status",
}


def require_env(value: str | None, name: str) -> str:
    """Check that a required environment variable exists."""

    if not value or not value.strip():
        raise RuntimeError(
            f"Missing {name}. Add it to your .env file."
        )

    return value.strip()


def validate_tool_request(
    tool_name: str,
    arguments: dict[str, Any]
) -> None:
    """Validate the requested MCP tool and its arguments."""

    if tool_name not in ASTEROID_TOOLS:
        raise ValueError(
            f"Unsupported tool '{tool_name}'. Allowed tools: "
            + ", ".join(sorted(ASTEROID_TOOLS))
        )

    if not isinstance(arguments, dict):
        raise ValueError(
            "tool_arguments must be a JSON object."
        )

    if tool_name == "check_asteroid_hazard":
        value = arguments.get("date_range")
        if not isinstance(value, str) or not value.strip():
            raise ValueError("date_range must be a non-empty string.")
    elif tool_name == "calculate_impact_probability":
        value = arguments.get("asteroid_id")
        if not isinstance(value, str) or not value.strip():
            raise ValueError("asteroid_id must be a non-empty string.")
    elif tool_name == "get_asteroid_details":
        value = arguments.get("asteroid_id")
        if not isinstance(value, str) or not value.strip():
            raise ValueError("asteroid_id must be a non-empty string.")
    elif tool_name == "get_upcoming_approaches":
        days = arguments.get("days", 7)
        if isinstance(days, bool) or not isinstance(days, int) or not 1 <= days <= 7:
            raise ValueError("days must be an integer between 1 and 7.")
    elif tool_name == "get_monitoring_status":
        if arguments:
            raise ValueError("get_monitoring_status does not accept arguments.")


async def call_mcp_tool(
    tool_name: str,
    tool_arguments: dict[str, Any]
) -> tuple[dict[str, Any], float]:
    """Connect to the MCP server and execute an asteroid tool."""

    validate_tool_request(tool_name, tool_arguments)

    started = time.perf_counter()

    async with Client(MCP_SERVER_URL) as mcp_client:
        result = await mcp_client.call_tool(
            tool_name,
            tool_arguments
        )

    elapsed_ms = (time.perf_counter() - started) * 1000

    if hasattr(result, "data") and isinstance(result.data, dict):
        result_data = result.data

    elif hasattr(result, "model_dump"):
        result_data = result.model_dump(mode="json")

    elif isinstance(result, dict):
        result_data = result

    else:
        result_data = {"result": str(result)}

    return result_data, elapsed_ms


def build_gemini_prompt(
    *,
    user_question: str,
    tool_name: str,
    mcp_result: dict[str, Any]
) -> str:
    """Create a prompt using the information returned by MCP."""

    result_json = json.dumps(
        mcp_result,
        indent=2,
        default=str
    )

    return f"""User question: {user_question}

MCP tool executed: {tool_name}

MCP tool result (factual source):
{result_json}

Explain the result clearly for a general audience.

Use only facts supported by the tool result.

Explain relevant dates, distances, velocities and hazardous
classifications when present.

A potentially hazardous classification does not mean an
asteroid will hit Earth.

A missing impact-risk record does not prove zero risk.

Do not invent probabilities, measurements or conclusions.

Mention missing or incomplete data.
"""


def generate_gemini_explanation(
    *,
    api_key: str,
    prompt: str,
    model: str
) -> str:
    """Send the MCP results to Gemini for an explanation."""

    gemini_client = genai.Client(api_key=api_key)

    response = gemini_client.models.generate_content(
        model=model,
        contents=prompt,
        config={
            "temperature": 0.2
        }
    )

    answer = getattr(response, "text", None)

    if not answer:
        raise RuntimeError(
            "Gemini returned an empty response."
        )

    return answer