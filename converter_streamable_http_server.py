
"""HTTP server for the NEO Tracking & Threat Advisor."""

import logging
import os

import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastmcp import FastMCP

from mcp_tools.converter_tools import TOOL_DEFINITIONS
from mcp_resources.converter_resources import RESOURCE_DEFINITIONS
from mcp_prompts.converter_prompts import PROMPT_DEFINITIONS
from mcp_tools.threat_routes import router as threat_router

logging.basicConfig(level=logging.INFO)

mcp = FastMCP("NEO Tracking & Threat Advisor")


def register_tools():
    """Register the MCP tools."""

    for item in TOOL_DEFINITIONS:
        mcp.tool(
            name=item["name"],
            description=item["description"]
        )(item["function"])


def register_resources():
    """Register the MCP resources."""

    for item in RESOURCE_DEFINITIONS:
        mcp.resource(
            uri=item["uri"],
            name=item["name"],
            description=item["description"]
        )(item["function"])


def register_prompts():
    """Register the MCP prompts."""

    for item in PROMPT_DEFINITIONS:
        mcp.prompt(
            name=item["name"],
            description=item["description"]
        )(item["function"])


register_tools()
register_resources()
register_prompts()

# Create the MCP application.
mcp_app = mcp.http_app()

app = FastAPI(
    lifespan=mcp_app.lifespan,
    title="NEO Tracking & Threat Advisor",
    description=(
        "REST API and MCP server for asteroid "
        "close-approach and impact-risk information."
    ),
    version="2.0.0"
)


@app.get("/", include_in_schema=False)
def root():
    """Redirect the root address to the API documentation."""

    return RedirectResponse(url="/docs")


@app.get("/health")
def health():
    """Check whether the service is running."""

    return {
        "service": "NEO MCP and REST API",
        "status": "ok"
    }


# Register REST API routes.
app.include_router(threat_router)

# Mount the MCP application.
app.mount("/", mcp_app)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000"))
    )
