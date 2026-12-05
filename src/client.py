"""Google Health API v4 client wrapper using google-api-python-client."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from src.timeframe import RecordType, build_filter, parse_timeframe

DEFAULT_SCOPES = [
    "https://www.googleapis.com/auth/googlehealth.activity_and_fitness.readonly",
    "https://www.googleapis.com/auth/googlehealth.health_metrics_and_measurements.readonly",
    "https://www.googleapis.com/auth/googlehealth.nutrition.readonly",
    "https://www.googleapis.com/auth/googlehealth.sleep.readonly",
]


def get_auth_status() -> dict[str, Any]:
    """Check whether valid Google Health OAuth credentials are present."""
    token_path = Path(os.environ.get("GOOGLE_HEALTH_TOKEN_FILE", "token.json"))
    if not token_path.exists():
        return {
            "authenticated": False,
            "token_file": str(token_path),
            "message": "Token file not found. Call `authenticate` to sign in.",
        }
    creds = Credentials.from_authorized_user_file(str(token_path), DEFAULT_SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_path.write_text(creds.to_json())
    return {
        "authenticated": bool(creds.valid),
        "expired": bool(creds.expired),
        "token_file": str(token_path),
        "scopes": list(creds.scopes or DEFAULT_SCOPES),
    }


def authenticate(
    credentials_file: str | None = None,
    token_file: str | None = None,
    open_browser: bool = True,
) -> dict[str, Any]:
    """Run OAuth2 InstalledAppFlow in the user's browser and save token.json."""
    creds_path = Path(
        credentials_file or os.environ.get("GOOGLE_HEALTH_CREDENTIALS_FILE", "credentials.json")
    )
    if not creds_path.exists():
        raise FileNotFoundError(
            f"OAuth client secrets file not found at {creds_path}. "
            "Download your OAuth Desktop client JSON from Google Cloud Console and "
            "pass its path or set GOOGLE_HEALTH_CREDENTIALS_FILE."
        )

    token_path = Path(token_file or os.environ.get("GOOGLE_HEALTH_TOKEN_FILE", "token.json"))
    flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), DEFAULT_SCOPES)
    creds = flow.run_local_server(port=0, open_browser=open_browser)
    token_path.write_text(creds.to_json())

    return {
        "authenticated": True,
        "token_file": str(token_path),
        "scopes": list(creds.scopes or DEFAULT_SCOPES),
    }


def load_credentials() -> Credentials:
    """Load OAuth2 credentials from GOOGLE_HEALTH_TOKEN_FILE (default: token.json)."""
    token_path = Path(os.environ.get("GOOGLE_HEALTH_TOKEN_FILE", "token.json"))
    if not token_path.exists():
        raise FileNotFoundError(
            f"Google Health OAuth token file not found at {token_path}. "
            "Set GOOGLE_HEALTH_TOKEN_FILE or place token.json in the working directory."
        )
    creds = Credentials.from_authorized_user_file(str(token_path), DEFAULT_SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_path.write_text(creds.to_json())
    return creds


def get_health_service(credentials: Credentials | None = None) -> Any:
    """Build the Google Health API v4 service client."""
    creds = credentials or load_credentials()
    return build("health", "v4", credentials=creds, cache_discovery=False)


def query_data_points(
    data_type: str,
    record_type: RecordType,
    timeframe: str,
    user_id: str = "me",
    reconcile: bool = True,
    page_size: int | None = None,
    service: Any | None = None,
) -> dict[str, Any]:
    """Query Google Health API v4 dataPoints (reconcile or list) with pagination."""
    svc = service or get_health_service()
    parent = f"users/{user_id}/dataTypes/{data_type}"
    filter_expr = build_filter(data_type=data_type, record_type=record_type, timeframe=timeframe)

    data_points_resource = svc.users().dataTypes().dataPoints()
    method = data_points_resource.reconcile if reconcile else data_points_resource.list

    all_points: list[dict[str, Any]] = []
    page_token: str | None = None

    while True:
        kwargs: dict[str, Any] = {"parent": parent, "filter": filter_expr}
        if page_size is not None:
            kwargs["pageSize"] = page_size
        if page_token is not None:
            kwargs["pageToken"] = page_token

        response = method(**kwargs).execute()
        points = response.get("dataPoints") or response.get("reconciledDataPoints") or []
        all_points.extend(points)

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return {
        "data_type": data_type,
        "timeframe": timeframe,
        "filter": filter_expr,
        "count": len(all_points),
        "data_points": all_points,
    }


def rollup_data_points(
    data_type: str,
    timeframe: str,
    window_size: str | None = None,
    user_id: str = "me",
    page_size: int | None = None,
    service: Any | None = None,
) -> dict[str, Any]:
    """Roll up Google Health API v4 dataPoints over physical time intervals."""
    svc = service or get_health_service()
    parent = f"users/{user_id}/dataTypes/{data_type}"
    start_dt, end_dt = parse_timeframe(timeframe)
    resolved_window = window_size or f"{max(1, int((end_dt - start_dt).total_seconds()))}s"

    data_points_resource = svc.users().dataTypes().dataPoints()
    all_points: list[dict[str, Any]] = []
    page_token: str | None = None

    while True:
        body: dict[str, Any] = {
            "range": {
                "startTime": start_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "endTime": end_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
            "windowSize": resolved_window,
        }
        if page_size is not None:
            body["pageSize"] = page_size
        if page_token is not None:
            body["pageToken"] = page_token

        response = data_points_resource.rollUp(parent=parent, body=body).execute()
        points = response.get("rollupDataPoints") or []
        all_points.extend(points)

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return {
        "data_type": data_type,
        "timeframe": timeframe,
        "window_size": resolved_window,
        "count": len(all_points),
        "rollup_data_points": all_points,
    }
