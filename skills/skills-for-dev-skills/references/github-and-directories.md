# Publish the right object to the right destination

Local creation ends with two verified files and a proposed listing. **Only publish when the user requests it.** Confirm the exact owner/repo and intended visibility before creating a remote. Inspect `git rev-parse --show-toplevel`, `git remote -v`, current branch/status and `git ls-remote --symref URL HEAD`. A skill folder inside another repository is not an independent checkout. If the remote has history, work from a fresh clone or integrate intentionally; do not force-push.

For a new, empty remote, initialize an independent checkout, stage the reviewed **source ZIP contents**, inspect `git diff --cached --stat` and keep the existing README. Commit only the intended files, then push the requested branch and verify `git rev-parse HEAD` against the hash in `git ls-remote origin refs/heads/main` (substitute the actual branch). Do not commit either ZIP as the only source. Never print tokens. A failed remote action is not a successful upload.

## About and Topics are a separate step

Read the reviewed `about` and `topics` in `release.json`. If the user requests complete GitHub publishing with metadata, apply them **and independently read them back**. A README, plugin manifest and git push do not change GitHub settings. If metadata was not requested, hand off copy-ready values and clearly label them proposed.

Example with an authenticated GitHub CLI (replace all uppercase slots; repeat the topic option for each desired addition):

```sh
gh repo view OWNER/REPO --json nameWithOwner,description,repositoryTopics,homepageUrl
gh repo edit OWNER/REPO --description "APPROVED ABOUT" --add-topic first-topic --add-topic second-topic
gh repo view OWNER/REPO --json nameWithOwner,description,repositoryTopics,homepageUrl
```

Verify the exact target, resulting description, requested topics, and preservation of unrelated topics and homepage. If using REST, GET current topics, merge and deduplicate, then PUT the merged list; the API replaces the complete topic set. A homepage is optional: leave it untouched unless a verified change was requested. If access fails, record which operations (push, About, topics) actually succeeded; do not silently drop a workflow or alter permissions.

## Directory handoff

- **GitHub / repository indexers:** provide the public repository with a discoverable `skills/SLUG/SKILL.md`; no guessed URLs, stars, badges or guarantees.
- **skills.sh:** share the real installation command after publishing. The directory uses CLI installations; a local package is not a listing.
- **agentskills.in / SkillsMP:** follow each directory's current submission or indexing instructions. A repository URL is not proof of acceptance.
- **Claude personal upload:** use the portable ZIP, not the source archive. For Claude Code marketplace distribution share the repository, marketplace ID and plugin install command.
- **Glama:** submit the MCP server separately if requested, using the verified maintainer and runnable container. Do not confuse a static skill listing with a hosted MCP service.

Handoff statuses should be explicit: built, tested, pushed (remote SHA), metadata applied (read-back values), submitted, or listed (observed URL). Sources: [GitHub CLI](https://cli.github.com/manual/gh_repo_edit), [GitHub topics API](https://docs.github.com/en/rest/repos/repos#replace-all-repository-topics), [skills.sh FAQ](https://skills.sh/docs/faq), [SkillsMP](https://skillsmp.com/about), [agentskills.in](https://www.agentskills.in/).
