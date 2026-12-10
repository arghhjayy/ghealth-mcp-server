"""Unit tests for every MCP tool in src.server."""

from __future__ import annotations

import asyncio
from unittest.mock import patch

import pytest

from src import server

EXPECTED_TOOLS = {
    "get_auth_status",
    "authenticate",
    "get_rollup",
    "get_steps",
    "get_distance",
    "get_floors",
    "get_active_zone_minutes",
    "get_active_energy_burned",
    "get_exercise",
    "get_sedentary_period",
    "get_vo2_max",
    "get_sleep",
    "get_sleep_temperature",
    "get_heart_rate",
    "get_resting_heart_rate",
    "get_hrv",
    "get_daily_hrv",
    "get_spo2",
    "get_respiratory_rate",
    "get_weight",
    "get_body_fat",
    "get_nutrition",
    "get_hydration",
}


def test_all_expected_tools_registered() -> None:
    """Verify every expected tool is registered on the FastMCP server."""
    registered = {tool.name for tool in asyncio.run(server.mcp.list_tools())}
    assert EXPECTED_TOOLS.issubset(registered)


def test_get_auth_status() -> None:
    """Test get_auth_status delegates to _get_auth_status."""
    expected = {"authenticated": True, "scopes": ["health.readonly"]}
    with patch("src.server._get_auth_status", return_value=expected) as mock_fn:
        result = server.get_auth_status()
    mock_fn.assert_called_once_with()
    assert result == expected


@pytest.mark.parametrize("credentials_file", [None, "custom_creds.json"])
def test_authenticate(credentials_file: str | None) -> None:
    """Test authenticate forwards credentials_file to _authenticate."""
    expected = {"authenticated": True}
    with patch("src.server._authenticate", return_value=expected) as mock_fn:
        result = server.authenticate(credentials_file=credentials_file)
    mock_fn.assert_called_once_with(credentials_file=credentials_file)
    assert result == expected


def test_get_rollup() -> None:
    """Test get_rollup forwards all arguments to rollup_data_points."""
    expected = {"rollupDataPoints": [{"value": 42}]}
    with patch("src.server.rollup_data_points", return_value=expected) as mock_rollup:
        result = server.get_rollup(
            data_type="steps",
            timeframe="7d",
            window_size="1d",
            user_id="user-123",
        )
    mock_rollup.assert_called_once_with(
        data_type="steps",
        timeframe="7d",
        window_size="1d",
        user_id="user-123",
    )
    assert result == expected


@pytest.mark.parametrize(
    ("tool_fn", "data_type"),
    [
        (server.get_steps, "steps"),
        (server.get_distance, "distance"),
        (server.get_floors, "floors"),
        (server.get_active_zone_minutes, "active-zone-minutes"),
        (server.get_active_energy_burned, "active-energy-burned"),
    ],
)
def test_aggregatable_activity_tools_aggregate_true(tool_fn, data_type: str) -> None:
    """Test activity tools call rollup_data_points when aggregate=True."""
    expected = {"rollupDataPoints": []}
    with patch("src.server.rollup_data_points", return_value=expected) as mock_rollup:
        result = tool_fn(timeframe="7d", user_id="user-1", reconcile=False, aggregate=True)
    mock_rollup.assert_called_once_with(data_type, "7d", user_id="user-1")
    assert result == expected


@pytest.mark.parametrize(
    ("tool_fn", "data_type"),
    [
        (server.get_steps, "steps"),
        (server.get_distance, "distance"),
        (server.get_floors, "floors"),
        (server.get_active_zone_minutes, "active-zone-minutes"),
        (server.get_active_energy_burned, "active-energy-burned"),
    ],
)
def test_aggregatable_activity_tools_aggregate_false(tool_fn, data_type: str) -> None:
    """Test activity tools call query_data_points when aggregate=False."""
    expected = {"dataPoints": []}
    with patch("src.server.query_data_points", return_value=expected) as mock_query:
        result = tool_fn(timeframe="7d", user_id="user-1", reconcile=False, aggregate=False)
    mock_query.assert_called_once_with(
        data_type, "interval", "7d", user_id="user-1", reconcile=False
    )
    assert result == expected


@pytest.mark.parametrize(
    ("tool_fn", "data_type", "domain", "default_timeframe", "extra_kwargs"),
    [
        (server.get_exercise, "exercise", "exercise", "7d", {"page_size": 25}),
        (server.get_sedentary_period, "sedentary-period", "interval", "1d", {}),
        (server.get_vo2_max, "run-vo2-max", "sample", "30d", {}),
        (server.get_sleep, "sleep", "sleep", "7d", {"page_size": 25}),
        (
            server.get_sleep_temperature,
            "daily-sleep-temperature-derivations",
            "daily",
            "7d",
            {},
        ),
        (server.get_heart_rate, "heart-rate", "sample", "1h", {}),
        (server.get_resting_heart_rate, "daily-resting-heart-rate", "daily", "7d", {}),
        (server.get_hrv, "heart-rate-variability", "sample", "7d", {}),
        (server.get_daily_hrv, "daily-heart-rate-variability", "daily", "7d", {}),
        (server.get_spo2, "oxygen-saturation", "sample", "1d", {}),
        (
            server.get_respiratory_rate,
            "respiratory-rate-sleep-summary",
            "sample",
            "7d",
            {},
        ),
        (server.get_weight, "weight", "sample", "30d", {}),
        (server.get_body_fat, "body-fat", "sample", "30d", {}),
        (server.get_nutrition, "nutrition-log", "sample", "1d", {}),
        (server.get_hydration, "hydration-log", "sample", "1d", {}),
    ],
)
def test_query_tools_defaults_and_custom_args(
    tool_fn,
    data_type: str,
    domain: str,
    default_timeframe: str,
    extra_kwargs: dict[str, int],
) -> None:
    """Test query-based tools forward expected data_type, domain, and options."""
    expected = {"dataPoints": [{"id": "dp-1"}]}

    with patch("src.server.query_data_points", return_value=expected) as mock_query:
        result_default = tool_fn()
    mock_query.assert_called_once_with(
        data_type,
        domain,
        default_timeframe,
        user_id="me",
        reconcile=True,
        **extra_kwargs,
    )
    assert result_default == expected

    with patch("src.server.query_data_points", return_value=expected) as mock_query:
        result_custom = tool_fn(timeframe="14d", user_id="user-2", reconcile=False)
    mock_query.assert_called_once_with(
        data_type,
        domain,
        "14d",
        user_id="user-2",
        reconcile=False,
        **extra_kwargs,
    )
    assert result_custom == expected
