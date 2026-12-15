# Build Coding Agent Skills

[العربية](README.ar.md) · [Skill](skills/skills-for-dev-skills/SKILL.md) · [License](LICENSE)

Build, test and package reusable coding-agent skills from a task brief, including domain helpers, a portable SKILL.md, and optional MCP and marketplace integrations. Use for developing new agent skills or preparing an existing one for distribution. بناء مهارات وكلاء البرمجة وتغليفها.

**Try it:** Build an agent skill for reviewing architecture decisions, implement any necessary helpers, test it, and prepare both ZIPs without publishing.

## Install the skill
 
**Create your first project locally.** From this checkout run the example below. It needs Python 3.12, not Docker, a GitHub token, or a running agent. The output path must not exist. The example makes a working ADR review skill; for real distribution, copy the brief, supply the actual task, owner and topics, and pass that project's approved license.

```sh
python skills/skills-for-dev-skills/scripts/create_project.py --brief skills/skills-for-dev-skills/assets/example-brief.json --license-file LICENSE --out ../review-decision-records
```

Inside the new project run `python tools/package_skill.py` and `python tools/package_skill.py --source`. The builder itself can be checked offline with `python tests/test_generator.py`; this runs the generator from an unpacked skill ZIP. For an agent-driven build, install the builder as follows.

Copy the entire `skills/skills-for-dev-skills/` directory into the target project's `.agents/skills/` (Codex) or `.claude/skills/` (Claude Code). Or from this checkout run `npx skills add . --list`; expect one skill, `skills-for-dev-skills`. After publishing, users can run `npx skills add OWNER/REPO --skill skills-for-dev-skills` with the actual repository. The native skill does not require MCP.

## Optional integrations

- **Python 3.12 / stdio:** create a venv (`python -m venv .venv`), activate it, then run `python -m pip install -r requirements.txt` and `python tests/smoke_mcp.py`. Configure a client to launch the absolute venv Python with the absolute path to `server.py`. Stdio waits for protocol messages; it is not a web page.
- **Docker:** build `docker build -t skills-for-dev-skills:local .`; merge the server in [mcp.json](mcp.json) into the client's existing `mcpServers`. It runs read-only over stdio without network or mounts. With the venv active, test `python tests/smoke_mcp.py --docker`.
- **Private remote HTTP:** run `python server.py --transport streamable-http --port 8000` on the SSH host. In another terminal on the client use `ssh -N -L 127.0.0.1:18000:127.0.0.1:8000 USER@HOST`; connect to `http://127.0.0.1:18000/mcp`. Stop both with Ctrl+C. No public web service or built-in public authentication is configured.
- **Claude plugin:** run `claude plugin validate . --strict`; try `claude --plugin-dir .` from the checkout. After publication add the actual repository via `claude plugin marketplace add OWNER/REPO`, then `claude plugin install skills-for-dev-skills@skills-for-dev-skills-catalog`. The plugin loads the skill, not the optional server.
- **Cursor / Glama:** the [Cursor rule](rules/skills-for-dev-skills.mdc) can be copied to `.cursor/rules/`. [glama.json](glama.json) identifies the maintainer; it does not submit the server for listing.

The server exposes the entrypoint and each bundled reference as Markdown resources, or via `get_guidelines` with a named document key. It does not execute skill scripts on callers' machines.

## Package and publish

Run `python tools/package_skill.py` for `dist/skills-for-dev-skills.zip` (skill upload), and `python tools/package_skill.py --source` for `dist/skills-for-dev-skills-source.zip` (GitHub repository). Verify with the same command plus `--check PATH_TO_ZIP`. Both archives use explicit file lists in [release.json](release.json). Add new public files there before building.

Extract the source ZIP into the intended standalone checkout, **including dotfiles**. Before pushing, confirm the owner/repository, branch, visibility and clean diff. Never replace the parent workspace's remote. After an authorized push, compare the remote commit with local HEAD; then set and read back GitHub About and Topics separately. A README edit does not change either field.

**Suggested About:** Build and test coding-agent skills from a brief, with an offline project generator, MCP, Docker, marketplace integration and reproducible ZIPs.  
**Topics:** agent-skills, skill-development, coding-agents, mcp-server, claude-code, codex

[skills.sh](https://skills.sh/docs/faq) tracks installs from a published repository; [agentskills.in](https://www.agentskills.in/) accepts a public repository URL. A local build is not an accepted listing.
