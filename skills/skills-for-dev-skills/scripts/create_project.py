"""Create a full skill repository from an approved brief; never overwrite an existing path."""
import argparse
import json
from pathlib import Path
import re
import sys

SKILL = Path(__file__).resolve().parents[1]
STARTER = SKILL / "assets" / "starter"
FIELDS = ("slug", "title", "title_ar", "description", "description_ar", "example", "example_ar",
          "ui_summary", "author", "maintainer", "license_id", "about", "topics", "workflow", "references")
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def valid_key(value):
    return (isinstance(value, str) and len(value) <= 64 and re.fullmatch(SLUG, value)
            and not re.fullmatch(r"con|prn|aux|nul|com[0-9]|lpt[0-9]", value))


def validate(b):
    if not isinstance(b, dict) or set(b) != set(FIELDS):
        raise ValueError("brief must have exactly these fields: " + ", ".join(FIELDS))
    for k in FIELDS:
        if k in ("topics", "workflow", "references"):
            continue
        s = b[k]
        if not isinstance(s, str) or not s.strip() or s != s.strip() or not s.isprintable():
            raise ValueError(f"{k} must be a nonempty single line")
    if not valid_key(b["slug"]) or not re.fullmatch(r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*", b["maintainer"]) or len(b["maintainer"]) > 39:
        raise ValueError("invalid slug or GitHub maintainer")
    if len(b["description"]) > 1024 or len(b["about"]) > 350 or not 25 <= len(b["ui_summary"]) <= 64:
        raise ValueError("description, About or UI summary length outside bounds")
    topics = b["topics"]
    if not isinstance(topics, list) or not 1 <= len(topics) <= 20 or not all(isinstance(t, str) and re.fullmatch(SLUG, t) and len(t) <= 50 for t in topics) or len(set(topics)) != len(topics):
        raise ValueError("supply 1-20 unique lowercase GitHub topics (max 50 chars each)")
    if not isinstance(b["workflow"], list) or not b["workflow"] or not all(isinstance(s, str) and s.strip() for s in b["workflow"]):
        raise ValueError("workflow must contain real Markdown instructions")
    refs = b["references"]
    if not isinstance(refs, dict) or not refs or not all(valid_key(k) and k not in ("skill", "missing-guide") and isinstance(v, str) and v.strip() for k,v in refs.items()):
        raise ValueError("references must map distinct portable document keys to nonempty Markdown")
    return b


def encoded(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def generate(brief, license_text):
    b = validate(brief)
    if not license_text.strip():
        raise ValueError("supply the approved, complete license text")
    name = b["slug"]
    prefix = f"skills/{name}/"
    # Keep the marketplace ID independent of an unconfirmed GitHub repository URL.
    market = name + "-catalog"
    docs = {"skill": "SKILL.md", **{k: f"references/{k}.md" for k in b["references"]}}
    tokens = {
        "SLUG": name, "MARKET": market, "AT": "@", "TITLE": b["title"], "TITLE_AR": b["title_ar"],
        "DESC": b["description"], "DESC_AR": b["description_ar"], "ABOUT": b["about"],
        "EXAMPLE": b["example"], "EXAMPLE_AR": b["example_ar"], "TOPICS": ", ".join(b["topics"]),
        "DOCUMENTS": json.dumps(docs, indent=4), "KEYS": ", ".join(json.dumps(k) for k in docs),
    }
    def template(n):
        return re.sub(r"@@([A-Z_]+)@@", lambda m: tokens[m[1]], (STARTER / (n + ".tmpl")).read_text(encoding="utf-8"))
    def q(s):
        return json.dumps(s, ensure_ascii=False)
    md = (f"---\nname: {name}\ndescription: {q(b['description'])}\nlicense: {q(b['license_id'])}\n---\n\n"
          f"# {b['title']}\n\n" + "\n\n".join(b["workflow"]) + "\n")
    links = [f"- [{k}]({v})" for k,v in docs.items() if k != "skill" and f"]({v})" not in md]
    if links:
        md += "\n## References\n\n" + "\n".join(links) + "\n"
    yml = ("interface:\n  display_name: " + q(b["title"]) + "\n  short_description: " + q(b["ui_summary"]) +
           "\n  default_prompt: " + q("Use $" + name + ". " + b["example"]) +
           '\n  icon_small: "./assets/icon.svg"\n  icon_large: "./assets/icon.svg"\npolicy:\n  allow_implicit_invocation: true\n')
    license_bytes = license_text.encode("utf-8")
    # Keep the template's MIT notice even when a project has a different authorized license.
    original_notice = (SKILL / "LICENSE").read_bytes()
    portable = {"SKILL.md": md, "agents/openai.yaml": yml, "LICENSE": license_bytes,
                "assets/icon.svg": (SKILL / "assets/icon.svg").read_bytes(),
                **{docs[k]: v.rstrip()+"\n" for k,v in b["references"].items()}}
    if original_notice != license_bytes:
        portable["TEMPLATE-NOTICE.txt"] = original_notice
    root = {dest: template(src) for dest,src in {
        "Dockerfile":"Dockerfile", ".dockerignore":"dockerignore", ".gitignore":"gitignore",
        ".gitattributes":"gitattributes", "server.py":"server.py", "tests/smoke_mcp.py":"smoke_mcp.py",
        ".github/workflows/check.yml":"check.yml", "requirements.txt":"requirements.txt",
        "tools/package_skill.py":"package_skill.py", "README.md":"README.md", "README.ar.md":"README.ar.md",
    }.items()}
    root.update({
        "LICENSE": license_bytes,
        ".claude-plugin/icon.png": (STARTER/"icon.png").read_bytes(),
        ".claude-plugin/plugin.json": encoded({"name":name, "description":b["description"], "version":"0.1.0",
                                               "license":b["license_id"], "author":{"name":b["author"]}}),
        ".claude-plugin/marketplace.json": encoded({"name":market, "description":b["about"], "owner":{"name":b["author"]},
                    "plugins":[{"name":name, "source":"./", "description":b["description"]}]}),
        "glama.json": encoded({"$schema":"https://glama.ai/mcp/schemas/server.json","maintainers":[b["maintainer"]]}),
        "mcp.json": encoded({"mcpServers":{name:{"command":"docker","args":[
            "run","--rm","-i","--network=none","--read-only",name+":local"]}}}),
        f"rules/{name}.mdc": "---\ndescription: "+q(b["description"])+"\nalwaysApply: false\n---\n\n"+
                    f"Use the installed {name} skill for the full workflow.\n\n"+b["workflow"][0]+"\n",
    })
    root["release.json"] = encoded({"name":name, "about":b["about"], "topics":b["topics"],
        "skill_files":sorted(portable), "repo_files":sorted([*root, "release.json"])})
    return {**root, **{prefix+k:v for k,v in portable.items()}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brief", required=True, type=Path)
    p.add_argument("--license-file", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path, help="new directory inside an existing parent")
    a = p.parse_args()
    files = generate(json.loads(a.brief.read_text(encoding="utf-8-sig")), a.license_file.read_text(encoding="utf-8-sig"))
    a.out.mkdir(exist_ok=False)
    for rel,data in files.items():
        f = a.out / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("xb") as out:
            out.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    print(f"Created {len(files)} files at {a.out.resolve()}. No Git, network or install actions performed.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as e:
        sys.exit(f"FAIL: {e}")
