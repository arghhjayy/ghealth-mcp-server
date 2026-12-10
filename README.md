# Google Health API v4 MCP Server

A FastMCP server wrapping the [Google Health API v4](https://developers.google.com/health) using `google-api-python-client`.

[![M8ven Score](https://m8ven.ai/badge/mcp/arghhjayy-ghealth-mcp-server-hkq2q8?v=f497af0f3405251db4b6a0c1dbb5e605)](https://m8ven.ai/mcp/arghhjayy-ghealth-mcp-server-hkq2q8?s=readme)

## Prerequisites

1. Python 3.11+ and [`uv`](https://docs.astral.sh/uv/).
2. Install dependencies:
   ```bash
   uv sync
   ```
3. Download your OAuth 2.0 **Desktop app** client secrets JSON from Google Cloud Console and save it as `credentials.json` (or set `GOOGLE_HEALTH_CREDENTIALS_FILE`).

## Add to Antigravity

Add the server to `~/.gemini/antigravity/mcp_config.json`:

```json
{
  "mcpServers": {
    "ghealth": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/mcp-server-ghealth",
        "run",
        "python",
        "-m",
        "src.server"
      ],
      "env": {
        "GOOGLE_HEALTH_CREDENTIALS_FILE": "/path/to/mcp-server-ghealth/credentials.json",
        "GOOGLE_HEALTH_TOKEN_FILE": "/path/to/mcp-server-ghealth/token.json"
      }
    }
  }
}
```

## Add to Claude

### Claude Desktop (macOS)

Add the same configuration to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "ghealth": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/mcp-server-ghealth",
        "run",
        "python",
        "-m",
        "src.server"
      ],
      "env": {
        "GOOGLE_HEALTH_CREDENTIALS_FILE": "/path/to/mcp-server-ghealth/credentials.json",
        "GOOGLE_HEALTH_TOKEN_FILE": "/path/to/mcp-server-ghealth/token.json"
      }
    }
  }
}
```

### Claude Code (CLI)

```bash
claude mcp add ghealth \
  -e GOOGLE_HEALTH_CREDENTIALS_FILE=/path/to/mcp-server-ghealth/credentials.json \
  -e GOOGLE_HEALTH_TOKEN_FILE=/path/to/mcp-server-ghealth/token.json \
  -- uv --directory /path/to/mcp-server-ghealth run python -m src.server
```

## Authenticating from the LLM Client

Once connected, ask your LLM client to:
1. Call `get_auth_status` to check if a valid token exists.
2. Call `authenticate` to open your browser, complete Google OAuth2 consent, and save `token.json`.

## Timeframe Parameter

Every health resource tool accepts a `timeframe` parameter:
- **Relative**: `30m`, `1h`, `1d`, `7d`, `2w`
- **Date range**: `"2026-03-01 to 2026-03-08"` or `"2026-03-01T00:00:00Z to 2026-03-02T00:00:00Z"`

## Development

```bash
uv run ruff check .
uv run ruff format --check .
```
