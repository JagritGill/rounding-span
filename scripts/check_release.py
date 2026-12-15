"""Check the exact staged release inventory before pushing."""
import ast
from pathlib import Path
import re
import subprocess

FILES = set("""
.github/workflows/verify.yml .gitignore AGENTS.md LICENSE NOTICE.md README.md
docs/architecture.md docs/related-work.md examples/batches.json rounding_span.py
scripts/check_release.py tests/test_rounding.py
""".split())
ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    inventory = {}
    for entry in git("ls-files", "--stage", "-z").decode().split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            mode, _, stage = meta.split()
            if stage != "0" or mode != "100644" or path in inventory:
                raise SystemExit(f"unexpected file mode/stage: {path}")
            inventory[path] = True
    if set(inventory) != FILES:
        raise SystemExit(f"unexpected inventory: {sorted(set(inventory) ^ FILES)}")
    pattern = re.compile(
        r"(?:AKI[A-Z0-9]{17}|gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{25,}"
        r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|/Users/[A-Za-z0-9_.-]+/|/home/[A-Za-z0-9_.-]+/)"
    )
    for filename in sorted(FILES):
        staged = git("show", f":{filename}")
        if (ROOT / filename).read_bytes() != staged:
            raise SystemExit(f"unstaged difference: {filename}")
        text = staged.decode("utf-8")
        if filename != "scripts/check_release.py" and pattern.search(text):
            raise SystemExit(f"credential or private path pattern: {filename}")
        if filename.endswith(".py"):
            ast.parse(text, filename=filename)
        if filename.endswith(".md"):
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if not link.startswith(("https://", "#")):
                    target = (Path(filename).parent / link.split("#", 1)[0]).as_posix()
                    if target not in FILES:
                        raise SystemExit(f"untracked local link in {filename}: {link}")
    print(f"release gate passed: {len(FILES)} exact files; syntax and local links checked")


if __name__ == "__main__":
    main()
