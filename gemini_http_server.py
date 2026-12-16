from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from mcp_prompts.converter_prompts import astronomy_enthusiast_summary

from simulated_gemini_client import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    MCP_SERVER_URL,
    build_gemini_prompt,
    call_mcp_tool,
    generate_gemini_explanation,
    require_env,
    validate_tool_request,
)

load_dotenv()

app = FastAPI(
    title="NEO Tracking & Threat Advisor - Gemini API",
    description=(
        "Calls an asteroid MCP tool and asks Gemini "
        "to explain its result."
    ),
    version="1.0.0",
)


class ExplainRequest(BaseModel):
    """Request body for the /explain endpoint."""

    question: str = Field(
        examples=["Which asteroids are passing closest to Earth?"]
    )
    tool_name: str = Field(
        examples=["check_asteroid_hazard"]
    )
    tool_arguments: dict[str, Any] = Field(
        examples=[{"date_range": "2026-11-18"}]
    )


class PromptExplainRequest(BaseModel):
    """Request body for the /prompt-explain endpoint."""

    prompt_name: str = Field(
        examples=["astronomy_enthusiast_summary"]
    )
    question: str = Field(
        examples=["Explain these asteroid observations in beginner-friendly language."]
    )
    prompt_arguments: dict[str, Any] = Field(
        examples=[{
            "asteroid_data": "Example asteroid data...",
            "detail_level": "beginner-friendly"
        }]
    )


def require_string(
    payload: dict[str, Any],
    key: str
) -> str:
    """Check that a required field contains a valid string."""

    value = payload.get(key)

    if not isinstance(value, str) or not value.strip():
        raise HTTPException(
            status_code=422,
            detail=f"Missing or invalid string field: {key}"
        )

    return value.strip()


def require_object(
    payload: dict[str, Any],
    key: str
) -> dict[str, Any]:
    """Check that a required field contains a JSON object."""

    value = payload.get(key)

    if not isinstance(value, dict):
        raise HTTPException(
            status_code=422,
            detail=f"Missing or invalid object field: {key}"
        )

    return value


def parse_explain_request(payload: Any) -> dict[str, Any]:
    """Validate an incoming explanation request."""

    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=400,
            detail="Request body must be a JSON object."
        )

    question = require_string(payload, "question")
    tool_name = require_string(payload, "tool_name")
    tool_arguments = require_object(
        payload,
        "tool_arguments"
    )

    try:
        validate_tool_request(tool_name, tool_arguments)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    return {
        "question": question,
        "tool_name": tool_name,
        "tool_arguments": tool_arguments
    }


@app.get("/")
async def root() -> dict[str, str]:
    """Display basic application information."""

    return {
        "service": "neo-gemini-mcp-client",
        "status": "ok",
        "health": "/health",
        "explain": "/explain",
        "documentation": "/docs"
    }


@app.get("/health")
async def health() -> dict[str, str]:
    """Check whether the application is running."""

    return {
        "status": "ok",
        "mcp_server_url": MCP_SERVER_URL,
        "gemini_model": GEMINI_MODEL
    }


@app.post("/prompt-explain")
async def prompt_explain(body: PromptExplainRequest) -> dict[str, Any]:
    """Run the astronomy MCP prompt template and explain it with Gemini.

    This HTTP endpoint uses the same prompt function registered with MCP.
    MCP Inspector remains the place to test the prompt over MCP transport.
    """

    if body.prompt_name != "astronomy_enthusiast_summary":
        raise HTTPException(
            status_code=422,
            detail="Unsupported prompt_name. Use astronomy_enthusiast_summary."
        )

    asteroid_data = body.prompt_arguments.get("asteroid_data")
    detail_level = body.prompt_arguments.get(
        "detail_level", "beginner-friendly"
    )

    if not isinstance(asteroid_data, str) or not asteroid_data.strip():
        raise HTTPException(
            status_code=422,
            detail="prompt_arguments.asteroid_data must be a non-empty string."
        )

    if not isinstance(detail_level, str) or not detail_level.strip():
        raise HTTPException(
            status_code=422,
            detail="prompt_arguments.detail_level must be a non-empty string."
        )

    try:
        api_key = require_env(
            GEMINI_API_KEY or os.getenv("GEMINI_API_KEY"),
            "GEMINI_API_KEY"
        )

        prompt_text = astronomy_enthusiast_summary(
            asteroid_data=asteroid_data.strip(),
            detail_level=detail_level.strip()
        )

        explanation = generate_gemini_explanation(
            api_key=api_key,
            prompt=(
                f"User question: {body.question}\\n\\n"
                f"{prompt_text}"
            ),
            model=os.getenv("GEMINI_MODEL", GEMINI_MODEL)
        )

        return {
            "prompt_name": body.prompt_name,
            "question": body.question,
            "prompt_arguments": body.prompt_arguments,
            "explanation": explanation
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Prompt explanation failed: {exc}"
        ) from exc


@app.post("/explain")
async def explain(body: ExplainRequest) -> dict[str, Any]:
    """Execute an MCP tool and explain its results using Gemini."""

    try:
        payload = parse_explain_request(
            body.model_dump()
        )

        api_key = require_env(
            GEMINI_API_KEY or os.getenv("GEMINI_API_KEY"),
            "GEMINI_API_KEY"
        )

        # Execute the selected MCP tool.
        mcp_result, elapsed_ms = await call_mcp_tool(
            payload["tool_name"],
            payload["tool_arguments"]
        )

        # Prepare the Gemini prompt.
        prompt = build_gemini_prompt(
            user_question=payload["question"],
            tool_name=payload["tool_name"],
            mcp_result=mcp_result
        )

        # Generate a natural-language explanation.
        explanation = generate_gemini_explanation(
            api_key=api_key,
            prompt=prompt,
            model=os.getenv("GEMINI_MODEL", GEMINI_MODEL)
        )

        return {
            "question": payload["question"],
            "tool_name": payload["tool_name"],
            "tool_arguments": payload["tool_arguments"],
            "mcp_server_url": MCP_SERVER_URL,
            "mcp_elapsed_ms": round(elapsed_ms, 2),
            "mcp_result": mcp_result,
            "explanation": explanation
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Integration request failed: {exc}"
        ) from exc