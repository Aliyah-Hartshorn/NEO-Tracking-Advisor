"""Prompt templates for the NEO Tracking & Threat Advisor."""


def planetary_defense_advisory(
    asteroid_data: str,
    audience: str = "planetary defense team",
) -> str:
    """Create a structured advisory from supplied asteroid data."""

    return f"""
You are assisting with a planetary-defense information report.

Audience: {audience}

Review the asteroid data supplied below and prepare a clear,
evidence-based advisory.

Include:
1. A short executive summary.
2. Asteroid names or identifiers.
3. Reported close-approach dates and miss distances.
4. Whether NASA classifies each object as potentially hazardous.
5. Any uncertainty or missing information.
6. Recommended monitoring or verification steps.

Important:
- Do not claim an impact is certain unless the supplied evidence
  explicitly supports that conclusion.
- Do not invent impact probabilities.
- Distinguish a potentially hazardous classification from a
  confirmed prediction of an Earth impact.
- State that the information should be checked against official
  NASA and NASA/JPL sources.
- If an impact probability is unavailable, clearly state that no
  published probability was supplied in the provided data.

Asteroid data:
{asteroid_data}
""".strip()


def astronomy_enthusiast_summary(
    asteroid_data: str,
    detail_level: str = "beginner-friendly",
) -> str:
    """Create an accessible educational asteroid summary."""

    return f"""
You are an astronomy educator.

Write a {detail_level} summary of the asteroid data below.

Explain:
- Which asteroids are approaching Earth.
- When the close approaches are expected to occur.
- What miss distance means.
- What the potentially hazardous classification means.
- Why a close approach does not automatically mean a collision.

Use plain language, define technical terms, and avoid sensational
claims. Do not invent values or imply that an impact is predicted
unless the supplied data establishes that fact.

If an impact probability is unavailable, clearly state that no
published probability was supplied in the provided data.

Asteroid data:
{asteroid_data}
""".strip()


PROMPT_DEFINITIONS = [
    {
        "name": "planetary_defense_advisory",
        "description": (
            "Create a structured planetary-defense advisory "
            "from supplied asteroid data."
        ),
        "function": planetary_defense_advisory,
    },
    {
        "name": "astronomy_enthusiast_summary",
        "description": (
            "Explain asteroid close approaches in accessible "
            "language for astronomy enthusiasts."
        ),
        "function": astronomy_enthusiast_summary,
    },
]