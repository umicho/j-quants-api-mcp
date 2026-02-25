"""CLI interface for J-Quants API MCP server."""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    if "--help" in argv or "-h" in argv:
        print("J-Quants API MCP Server")
        print()
        print("Usage: j-quants-api-mcp [options]")
        print()
        print("Options:")
        print("  -h, --help     Show this help message and exit")
        print("  --version      Show version information")
        print()
        print("Environment variables:")
        print("  JQUANTS_API_KEY  J-Quants API key (required)")
        return 0

    if "--version" in argv:
        from j_quants_api_mcp import __version__

        print(f"j-quants-api-mcp version {__version__}")
        return 0

    from j_quants_api_mcp.server import run_server

    try:
        run_server()
        return 0
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        return 0
    except Exception as e:
        print(f"Error starting server: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
