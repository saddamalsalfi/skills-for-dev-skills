"""Build a new skill from an installed (ZIP-extracted) builder, without network or a Git host."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
NAME = "skills-for-dev-skills"


def run(*args, cwd, ok=True):
    p = subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if ok != (p.returncode == 0):
        raise AssertionError((p.returncode, p.stdout, p.stderr))
    return p


class GeneratorTests(unittest.TestCase):
    def test_installed_builder_creates_independent_project(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            run(ROOT/"tools/package_skill.py", cwd=ROOT)
            with ZipFile(ROOT/"dist"/(NAME+".zip")) as z:
                self.assertEqual([p for p in z.namelist() if p.endswith("/SKILL.md")], [NAME+"/SKILL.md"])
                z.extractall(tmp/"installed")
            builder = tmp/"installed"/NAME
            create = builder/"scripts/create_project.py"
            sample = builder/"assets/example-brief.json"
            brief = json.loads(sample.read_text(encoding="utf-8"))
            child, slug = tmp/"unrelated-checkout", brief["slug"]
            args = [create, "--brief", sample, "--license-file", builder/"LICENSE", "--out", child]
            run(*args, cwd=tmp)
            entry = child/"skills"/slug/"SKILL.md"
            untouched = entry.read_bytes()
            self.assertIn(brief["description"].encode(), untouched)
            for key, content in brief["references"].items():
                self.assertEqual((entry.parent/"references"/(key+".md")).read_text(encoding="utf-8").strip(),content.strip())
            self.assertEqual(json.loads((child/"glama.json").read_text())["maintainers"],[brief["maintainer"]])
            self.assertEqual(json.loads((child/"release.json").read_text())["topics"],brief["topics"])
            run(*args, cwd=tmp, ok=False)
            self.assertEqual(entry.read_bytes(), untouched)
            self.assertFalse((child/".git").exists())
            (child/".env").write_text("LOCAL-ONLY TEST FIXTURE")
            (entry.parent/"scratch.txt").write_text("not on allowlist")
            archives = {}
            for flag, filename in (([],slug+".zip"),(["--source"],slug+"-source.zip")):
                run(child/"tools/package_skill.py", *flag, cwd=tmp)
                archive = child/"dist"/filename
                run(child/"tools/package_skill.py", *flag, "--check", archive, cwd=tmp)
                archives[filename] = archive.read_bytes()
                with ZipFile(archive) as z:
                    self.assertFalse(any(Path(n).name in {".env","scratch.txt"} for n in z.namelist()))
                    if flag:
                        for needed in ["Dockerfile","mcp.json",".github/workflows/check.yml","tests/smoke_mcp.py",
                                       ".claude-plugin/marketplace.json",f"rules/{slug}.mdc","README.ar.md"]:
                            self.assertIn(needed,z.namelist())
                        z.extractall(tmp/"source")
                    else:
                        self.assertNotIn("server.py",z.namelist())
                        self.assertEqual(z.read(slug+"/SKILL.md"),untouched)
            for flag, filename in (([],slug+".zip"),(["--source"],slug+"-source.zip")):
                run(tmp/"source/tools/package_skill.py", *flag, cwd=tmp)
                self.assertEqual((tmp/"source/dist"/filename).read_bytes(),archives[filename])
            entry.write_text("changed since packaging",encoding="utf-8")
            run(child/"tools/package_skill.py","--check",child/"dist"/(slug+".zip"),cwd=tmp,ok=False)
            brief["slug"]="Invalid Name"; invalid=tmp/"bad.json"
            invalid.write_text(json.dumps(brief),encoding="utf-8")
            run(create,"--brief",invalid,"--license-file",builder/"LICENSE","--out",tmp/"invalid",cwd=tmp,ok=False)
            self.assertFalse((tmp/"invalid").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
