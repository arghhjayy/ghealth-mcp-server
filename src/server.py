"""FastMCP server wrapping Google Health API v4 resources."""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from src.client import authenticate as _authenticate
from src.client import get_auth_status as _get_auth_status
from src.client import query_data_points, rollup_data_points

mcp = FastMCP("Google Health API v4")


# --- Authentication ---


@mcp.tool()
def get_auth_status() -> dict[str, Any]:
    """Check whether Google Health OAuth credentials are configured and valid."""
    return _get_auth_status()


@mcp.tool()
def authenticate(credentials_file: str | None = None) -> dict[str, Any]:
    """Authenticate with Google Health via browser OAuth2 and save token.json."""
    return _authenticate(credentials_file=credentials_file)


@mcp.tool()
def get_rollup(
    data_type: str,
    timeframe: str = "1d",
    window_size: str | None = None,
    user_id: str = "me",
) -> dict[str, Any]:
    """Get aggregated rollup data for any supported data type over a physical timeframe."""
    return rollup_data_points(
        data_type=data_type,
        timeframe=timeframe,
        window_size=window_size,
        user_id=user_id,
    )


# --- Activity & Exercise ---


@mcp.tool()
def get_steps(
    timeframe: str = "1d",
    user_id: str = "me",
    reconcile: bool = True,
    aggregate: bool = True,
) -> dict[str, Any]:
    """Get step counts for a relative timeframe (e.g. '1h', '1d', '7d') or date range."""
    if aggregate:
        return rollup_data_points("steps", timeframe, user_id=user_id)
    return query_data_points("steps", "interval", timeframe, user_id=user_id, reconcile=reconcile)


@mcp.tool()
def get_distance(
    timeframe: str = "1d",
    user_id: str = "me",
    reconcile: bool = True,
    aggregate: bool = True,
) -> dict[str, Any]:
    """Get distance traveled for a relative timeframe or date range."""
    if aggregate:
        return rollup_data_points("distance", timeframe, user_id=user_id)
    return query_data_points(
        "distance", "interval", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_floors(
    timeframe: str = "1d",
    user_id: str = "me",
    reconcile: bool = True,
    aggregate: bool = True,
) -> dict[str, Any]:
    """Get floors climbed for a relative timeframe or date range."""
    if aggregate:
        return rollup_data_points("floors", timeframe, user_id=user_id)
    return query_data_points("floors", "interval", timeframe, user_id=user_id, reconcile=reconcile)


@mcp.tool()
def get_active_zone_minutes(
    timeframe: str = "1d",
    user_id: str = "me",
    reconcile: bool = True,
    aggregate: bool = True,
) -> dict[str, Any]:
    """Get active zone minutes for a relative timeframe or date range."""
    if aggregate:
        return rollup_data_points("active-zone-minutes", timeframe, user_id=user_id)
    return query_data_points(
        "active-zone-minutes", "interval", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_active_energy_burned(
    timeframe: str = "1d",
    user_id: str = "me",
    reconcile: bool = True,
    aggregate: bool = True,
) -> dict[str, Any]:
    """Get active energy burned (calories) for a relative timeframe or date range."""
    if aggregate:
        return rollup_data_points("active-energy-burned", timeframe, user_id=user_id)
    return query_data_points(
        "active-energy-burned", "interval", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_exercise(
    timeframe: str = "7d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get exercise sessions for a relative timeframe or date range."""
    return query_data_points(
        "exercise", "exercise", timeframe, user_id=user_id, reconcile=reconcile, page_size=25
    )


@mcp.tool()
def get_sedentary_period(
    timeframe: str = "1d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get sedentary periods for a relative timeframe or date range."""
    return query_data_points(
        "sedentary-period", "interval", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_vo2_max(
    timeframe: str = "30d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get run VO2 max estimates for a relative timeframe or date range."""
    return query_data_points(
        "run-vo2-max", "sample", timeframe, user_id=user_id, reconcile=reconcile
    )


# --- Sleep ---


@mcp.tool()
def get_sleep(timeframe: str = "7d", user_id: str = "me", reconcile: bool = True) -> dict[str, Any]:
    """Get sleep sessions for a relative timeframe or date range."""
    return query_data_points(
        "sleep", "sleep", timeframe, user_id=user_id, reconcile=reconcile, page_size=25
    )


@mcp.tool()
def get_sleep_temperature(
    timeframe: str = "7d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get daily sleep temperature derivations for a relative timeframe or date range."""
    return query_data_points(
        "daily-sleep-temperature-derivations",
        "daily",
        timeframe,
        user_id=user_id,
        reconcile=reconcile,
    )


# --- Heart & Vitals ---


@mcp.tool()
def get_heart_rate(
    timeframe: str = "1h", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get heart rate samples for a relative timeframe or date range."""
    return query_data_points(
        "heart-rate", "sample", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_resting_heart_rate(
    timeframe: str = "7d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get daily resting heart rate for a relative timeframe or date range."""
    return query_data_points(
        "daily-resting-heart-rate", "daily", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_hrv(timeframe: str = "7d", user_id: str = "me", reconcile: bool = True) -> dict[str, Any]:
    """Get heart rate variability (HRV) samples for a relative timeframe or date range."""
    return query_data_points(
        "heart-rate-variability", "sample", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_daily_hrv(
    timeframe: str = "7d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get daily heart rate variability (HRV) summaries for a relative timeframe or date range."""
    return query_data_points(
        "daily-heart-rate-variability", "daily", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_spo2(timeframe: str = "1d", user_id: str = "me", reconcile: bool = True) -> dict[str, Any]:
    """Get oxygen saturation (SpO2) samples for a relative timeframe or date range."""
    return query_data_points(
        "oxygen-saturation", "sample", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_respiratory_rate(
    timeframe: str = "7d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get respiratory rate sleep summaries for a relative timeframe or date range."""
    return query_data_points(
        "respiratory-rate-sleep-summary",
        "sample",
        timeframe,
        user_id=user_id,
        reconcile=reconcile,
    )


# --- Body Composition ---


@mcp.tool()
def get_weight(
    timeframe: str = "30d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get weight measurements for a relative timeframe or date range."""
    return query_data_points("weight", "sample", timeframe, user_id=user_id, reconcile=reconcile)


@mcp.tool()
def get_body_fat(
    timeframe: str = "30d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get body fat percentage measurements for a relative timeframe or date range."""
    return query_data_points("body-fat", "sample", timeframe, user_id=user_id, reconcile=reconcile)


# --- Nutrition & Hydration ---


@mcp.tool()
def get_nutrition(
    timeframe: str = "1d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get nutrition logs for a relative timeframe or date range."""
    return query_data_points(
        "nutrition-log", "sample", timeframe, user_id=user_id, reconcile=reconcile
    )


@mcp.tool()
def get_hydration(
    timeframe: str = "1d", user_id: str = "me", reconcile: bool = True
) -> dict[str, Any]:
    """Get hydration logs for a relative timeframe or date range."""
    return query_data_points(
        "hydration-log", "sample", timeframe, user_id=user_id, reconcile=reconcile
    )


def main() -> None:
    """Run the FastMCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
