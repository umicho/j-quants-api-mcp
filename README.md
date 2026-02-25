# j-quants-api-mcp

MCP server for calling J-Quants API v2 endpoints.

## Setup

```bash
# Install
uv sync --group dev

# Run
JQUANTS_API_KEY=your-key uv run j-quants-api-mcp

# Test
uv run pytest
```

## .mcp.json

```json
{
  "mcpServers": {
    "j-quants-api": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "/path/to/j-quants-api-mcp", "run", "j-quants-api-mcp"],
      "env": {
        "JQUANTS_API_KEY": "your-api-key"
      }
    }
  }
}
```
