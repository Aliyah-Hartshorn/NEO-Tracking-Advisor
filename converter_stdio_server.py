"""STDIO MCP server for the NEO Tracking & Threat Advisor."""

import logging

from fastmcp import FastMCP

from mcp_tools.converter_tools import TOOL_DEFINITIONS
from mcp_resources.converter_resources import RESOURCE_DEFINITIONS
from mcp_prompts.converter_prompts import PROMPT_DEFINITIONS

logging.basicConfig(level=logging.INFO)

mcp = FastMCP("NEO Tracking & Threat Advisor")


def register_tools() -> None:
    """Register all project tools with FastMCP."""
    for item in TOOL_DEFINITIONS:
        mcp.tool(
            name=item["name"],
            description=item["description"],
        )(item["function"])


def register_resources() -> None:
    """Register all project resources with FastMCP."""
    for item in RESOURCE_DEFINITIONS:
        mcp.resource(
            uri=item["uri"],
            name=item["name"],
            description=item["description"],
        )(item["function"])


def register_prompts() -> None:
    """Register all project prompts with FastMCP."""
    for item in PROMPT_DEFINITIONS:
        mcp.prompt(
            name=item["name"],
            description=item["description"],
        )(item["function"])


register_tools()
register_resources()
register_prompts()


if __name__ == "__main__":
    mcp.run()