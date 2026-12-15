---
name: skills-for-dev-skills
description: "Build, test and package reusable coding-agent skills from a task brief, including domain helpers, a portable SKILL.md, and optional MCP and marketplace integrations. Use for developing new agent skills or preparing an existing one for distribution. بناء مهارات وكلاء البرمجة وتغليفها."
license: "MIT"
---

# Build Coding Agent Skills

Use this skill when the deliverable is another agent skill, not when the user only wants that skill's underlying task performed. Produce the working files in the requested directory. Do not publish, install globally or edit a remote as a side effect of building.

## 1. Design the target skill

Define a representative user request, inputs, expected artifact, failure case and an example that should not activate it. Inspect the destination before writing. Capture its own name, triggers, language, license, maintainer, About and topics; do not reuse this builder's identity. For domain code, brief fields and a test oracle, follow [authoring and implementation](references/author-and-implement.md).

## 2. Generate the project and finish the domain work

For a complete distributable project, adapt [the example JSON brief](assets/example-brief.json). Supply the approved full license text separately. From **this installed skill's directory**, invoke the [local generator](scripts/create_project.py):

```sh
python scripts/create_project.py --brief BRIEF.json --license-file LICENSE --out NEW_PROJECT_DIRECTORY
```

The generator writes a new directory and stops if it already exists. It does not install dependencies, access GitHub or implement the new skill's domain-specific algorithm. Implement any requested helpers, document their input, output and error behavior, and test against a real fixture. Update the release allowlists for added files. For a narrow edit to an existing skill, change only the relevant files; do not regenerate the repository in place.

When using MCP alone, you receive the Markdown guidance but not a local executable. Install the full skill folder to use the generator, or implement the files from the runtime contract and test them; do not claim a generator run from a resource read.

## 3. Prove both ways of using the skill

Test the actual task against its expected result, then follow [runtime and delivery](references/runtime-and-delivery.md) for native discovery, stdio/HTTP MCP, Docker, Claude plugin, rule, CI and packaging. Keep optional integrations separate from the native workflow. Compare an installed copy and an extracted source build with the original; a ZIP checksum or a passing metadata validator alone does not prove domain behavior.

## 4. Hand off or publish

Return the paths of both ZIPs, install and test commands, checks run/skipped, and any remaining decisions in the user's language. If GitHub or directory publication is requested, follow [publishing and metadata](references/github-and-directories.md): verify the destination, push source not just a ZIP, confirm the remote commit, apply approved About and Topics separately and read them back. Describe a listing as live only after observing it.
