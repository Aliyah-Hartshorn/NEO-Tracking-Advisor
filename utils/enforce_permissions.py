from fastapi import HTTPException
from utils.get_principal import Principal

REQUIRED_ROLES = {"utility.read", "conversion.run"}
REQUIRED_SCOPES = {"miles:convert"}


def enforce_permissions(p: Principal):
    """Check whether the principal has the required roles and scopes."""

    missing_roles = REQUIRED_ROLES - p.roles
    missing_scopes = REQUIRED_SCOPES - p.scopes

    if missing_roles or missing_scopes:
        raise HTTPException(
            status_code=403,
            detail={
                "error": "forbidden",
                "missing_roles": sorted(missing_roles),
                "missing_scopes": sorted(missing_scopes),
            },
        )