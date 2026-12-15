# Runtime and distribution contract

| Layer | Files in a full repository | What to verify |
| --- | --- | --- |
| Native skill | `skills/SLUG/SKILL.md`, `references/`, `agents/openai.yaml`, icons, license, necessary scripts/assets | Name matches folder; references resolve *inside the installed copy*. The default prompt names the skill. No MCP server is needed for native use. |
| Read-only MCP service | `server.py`, `requirements.txt`, `mcp.json` | Serve the same canonical Markdown, not a second copy. Map known keys to fixed paths. Offer resource reads and a tool for clients that only discover tools; reject unknown keys. |
| Container | `Dockerfile`, `.dockerignore` | Copy only necessary files, use a non-root user, reserve stdout for stdio frames. The example client uses stdin, no TTY, no host mount, no network. Keep dependencies and tag consistent with the launcher. |
| Discovery | `.claude-plugin/plugin.json`, `marketplace.json` beside it, square icon, `rules/SLUG.mdc`, `glama.json` | Descriptions, icon, version and attribution describe this project. Keep Cursor's rule optional. A Glama maintainer file is not a listing. Bump the plugin version on a real release. |
| Repository | English and Arabic READMEs, license, ignore files, `release.json`, packaging tool, tests and CI | Include practical prompts, installation for Codex/Claude, Docker/HTTP instructions, two package commands, metadata and publishing steps. |

## Runtime checks

Use Python 3.12 in an isolated environment; install the declared MCP dependency there. Run `python tests/smoke_mcp.py`. The client starts the service from another directory and checks protocol initialization, discovery, each resource and tool result against its source, the default document, and rejection of an unknown key. Check both stdio and loopback Streamable HTTP. The server delivers instructions, not code execution or access to the user's repository.

Build the tagged image with `docker build -t SLUG:local .`, then run `python tests/smoke_mcp.py --docker`. This exercises the actual client config rather than merely parsing JSON. Docker/stdio is local to the client. For a private remote use loopback HTTP on the remote host plus an authenticated SSH tunnel; an exposed public HTTP service needs its own deployment and authentication design. See [MCP transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports).

## Reproducible delivery

Run `python tools/package_skill.py` and the same command with `--source`. The native ZIP must contain one top-level slug folder; repository source must contain the actual project files at the archive root, including dotfiles. Check each archive with the matching mode and `--check ZIP`. Do not ship a parent repository, credentials, environments, caches, nested build outputs or review logs. If adding files, review and update the allowlists: a successful build only checks what is listed.

Unpack source into an unrelated temporary directory. Rebuild both ZIPs there, compare bytes, exercise the unpacked runtime, and try the installed native skill without the source checkout. Run `npx skills add . --list` (one expected skill) and `claude plugin validate . --strict` where available. Test examples in a disposable project. CI should build both archives and run the Python and container smoke tests on Linux. Report locally skipped checks separately from CI actually observed.

Reference formats: [Agent Skills](https://agentskills.io/specification), [Claude plugin manifest](https://code.claude.com/docs/en/plugins-reference).
