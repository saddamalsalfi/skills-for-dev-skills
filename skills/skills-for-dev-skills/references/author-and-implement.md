# Make the skill solve a real task

## Define the observable result

Record the actor, triggers, input artifacts, target output and what would count as an error. Use imperative steps for decisions that affect correctness. Replace “produce professional output” with a test, such as “each unresolved decision cites the input file; accepted decisions are not reopened.” Define a near-miss request that should *not* trigger the skill. Match the user's language without translating identifiers or commands.

Write the thin entrypoint first: portable slug matching the folder, meaningful YAML description, workflow, checks and relative links. Put specialist guidance in references with a sentence saying **when** each applies. Do not copy the same workflow into the rule, README and server.

## Turn the brief into working files

Use [the sample brief](../assets/example-brief.json) as the *shape*, not the content. The local generator expects UTF-8 JSON:

- Identity: `slug`, `title`, `title_ar`, `description`, `description_ar`, `ui_summary` (25–64 characters). A slug is lowercase ASCII words separated by single hyphens, at most 64 characters.
- Discovery: `example` and `example_ar` are realistic activation requests; `about` is a short public summary; `topics` is a focused list of distinct lowercase discovery terms.
- Attribution: `author` is the approved public display name; `maintainer` is the GitHub login, not the repository name. Use `license_id` and a matching complete license file approved for *this* project; never borrow another skill's owner or license by accident. Keep the starter's MIT notice with redistributed code.
- Behavior: `workflow` is an array of Markdown paragraphs or sections. `references` maps short lowercase document keys to the actual Markdown. Every key becomes a readable reference, an MCP document and an input accepted by the read tool.

Run `python scripts/create_project.py --brief BRIEF.json --license-file LICENSE --out NEW_DIRECTORY` from the installed skill directory. The parent must exist, and the output must not. Paths are arguments, not shell fragments. The generator creates the full distribution **locally**; no Git or network action is implied.

For an existing target, inspect its status and project instructions, generate a reference tree in a separate empty location and merge only requested changes. Do not reinitialize a repository, replace an existing branch, or reset someone else's files.

## Implement the actual domain code

The starter implements distribution and document access, not the requested domain algorithm. Decide whether the task needs executable code. A checklist may not. Repeated parsing, conversion or validation often does. Put necessary helpers in the *installed* skill's `scripts/`, not in repository-only `tools/`. Use configurable arguments, validate inputs before writing, document dependencies and make error exits meaningful. Resolve bundled assets from the script location, not the caller's working directory. Add every new distributable file to `release.json`.

Exercise one representative fixture with a known outcome, a malformed/missing input, and a second run. For a mutating helper, test it on a copy and compare before/after, including preservation of unrelated inputs. For example, a table-checking skill could accept a two-column fixture, report one missing column by name, and leave the input byte-identical. Do not claim this example implements table checking; write and test the code for the actual brief.

**Behavioral evaluation:** run one in-scope request using only the installed package and one nearby out-of-scope request. Check the result against the reader's goal rather than counting headings. If no agent runtime was exercised, label the check structural or protocol-only. Keep generated fixtures and logs out of the distribution.
