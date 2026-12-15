"""Read-only MCP access to the bundled skill and its references."""
import argparse
from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

NAME = "skills-for-dev-skills"
ROOT = Path(__file__).resolve().parent / "skills" / NAME
Guideline = Literal["skill", "author-and-implement", "github-and-directories", "runtime-and-delivery"]
DOCUMENTS = {
    "skill": "SKILL.md",
    "author-and-implement": "references/author-and-implement.md",
    "github-and-directories": "references/github-and-directories.md",
    "runtime-and-delivery": "references/runtime-and-delivery.md"
}


def create_server(port: int) -> FastMCP:
    # Eagerly load only bundled resources. No caller-supplied path is opened.
    texts = {key: (ROOT / path).read_text(encoding="utf-8") for key, path in DOCUMENTS.items()}
    server = FastMCP(
        NAME, host="127.0.0.1", port=port, streamable_http_path="/mcp",
        stateless_http=True, json_response=True,
        instructions="Start with the skill, then read the reference for the requested task.",
    )

    def reader(key: str):
        def read() -> str:
            return texts[key]
        return read

    for key, path in DOCUMENTS.items():
        server.resource(f"skill://{NAME}/{path}", name=key, mime_type="text/markdown")(reader(key))

    @server.tool(annotations=ToolAnnotations(
        readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
    ))
    def get_guidelines(document: Guideline = "skill") -> str:
        """Read the skill or a named reference. Does not inspect or modify the user's project."""
        return texts[document]

    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    parser.add_argument("--port", type=int, default=8000, help="loopback port for HTTP (default: 8000)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    create_server(args.port).run(transport=args.transport)
