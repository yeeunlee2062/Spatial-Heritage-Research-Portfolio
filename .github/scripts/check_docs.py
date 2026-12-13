"""Repository checks for the documents.

  python .github/scripts/check_docs.py

1. No middle dots (U+00B7, U+30FB, U+2027, U+2219) in Markdown, SVG, YAML and HTML files.
2. Every relative link and image in a Markdown file (Markdown syntax or <img src>) points to an
   existing file or folder of the repository.
Exits with status 1 and a list of problems if a check fails.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
DOTS = re.compile("[·・‧∙]")
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|<img[^>]+src=\"([^\"]+)\"")
SKIP = ("http://", "https://", "mailto:", "#")


def files(*suffixes):
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and p.suffix in suffixes and ".git" not in p.relative_to(ROOT).parts:
            yield p


def main():
    problems = []
    for p in files(".md", ".svg", ".yml", ".yaml", ".html"):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if DOTS.search(line):
                problems.append(f"{p.relative_to(ROOT)}:{i}: middle dot")
    links = 0
    for p in files(".md"):
        text = re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
        for m in LINK.finditer(text):
            target = m.group(1) or m.group(2)
            if target.startswith(SKIP):
                continue
            links += 1
            path = unquote(target.split("#")[0].split("?")[0])
            if not (p.parent / path).resolve().exists():
                problems.append(f"{p.relative_to(ROOT)}: broken link {target}")
    print(f"checked {links} relative links")
    for x in problems:
        print(x)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
