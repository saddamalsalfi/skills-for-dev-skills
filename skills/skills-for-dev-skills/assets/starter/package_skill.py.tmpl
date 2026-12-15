"""Build or byte-check an allowlisted portable skill or repository archive."""
import argparse
import io
import json
import re
import sys
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]


def selected(root, names):
    data = {}
    for name in names:
        parts = PurePosixPath(name).parts
        if (not parts or not re.fullmatch(r"[A-Za-z0-9_./-]+", name) or
            name != "/".join(parts) or name.startswith("/") or ".." in parts or
            any(p in {".git", ".venv", "dist", "__pycache__"} or p.startswith(".env") for p in parts)):
            raise ValueError(f"invalid distribution path: {name}")
        path = root / name
        if path.resolve() != path or not path.is_file() or name in data:
            raise ValueError(f"missing, linked or duplicate distribution file: {name}")
        data[name] = path.read_bytes()
    return data


def package(source):
    config = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
    name = config["name"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        raise ValueError("invalid skill name")
    skill = selected(ROOT / "skills" / name, config["skill_files"])
    if not {"SKILL.md", "LICENSE"} <= skill.keys() or skill["LICENSE"] != (ROOT / "LICENSE").read_bytes():
        raise ValueError("missing entrypoint or inconsistent license")
    if source:
        files = selected(ROOT, config["repo_files"])
        if "release.json" not in files or any(n.startswith("skills/") for n in files):
            raise ValueError("invalid repository allowlist")
        files.update({f"skills/{name}/{k}": v for k, v in skill.items()})
    else:
        files = {f"{name}/{k}": v for k, v in skill.items()}
    return name, files


def check(archive, files):
    with ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(files):
            raise ValueError("archive file list differs from allowlist")
        for name, data in files.items():
            if z.getinfo(name).file_size != len(data) or z.read(name) != data:
                raise ValueError("content differs: " + name)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", action="store_true")
    ap.add_argument("--check", type=Path, metavar="ZIP")
    args = ap.parse_args()
    name, files = package(args.source)
    path = args.check
    if path is None:
        path = ROOT / "dist" / (name + ("-source" if args.source else "") + ".zip")
        buf = io.BytesIO()
        with ZipFile(buf, "w") as z:
            for member, data in sorted(files.items()):
                entry = ZipInfo(member, (1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                # Stored entries avoid different deflate encoders changing otherwise identical archives.
                z.writestr(entry, data, compress_type=ZIP_STORED)
        check(buf, files)
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(buf.getvalue())
    check(path, files)
    print(f"OK: {path.name} ({len(files)} verified files)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        sys.exit(f"FAIL: {exc}")
