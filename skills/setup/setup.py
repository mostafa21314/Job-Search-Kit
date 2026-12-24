"""Create your private files, or see what's still missing.

    python setup.py            copy the blank templates into shared/
    python setup.py --check    list the questions that aren't answered yet

Existing files are never overwritten. Python standard library only.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
TEMPLATES, SHARED = KIT / "templates", KIT / "shared"
QUESTION = re.compile(r"\[\[(ASK|OPTIONAL)(?:: ?(.*?))?\]\]")


def create():
    SHARED.mkdir(exist_ok=True)
    for template in sorted(TEMPLATES.iterdir()):
        target = SHARED / template.name
        if target.exists():
            print(f"  kept     shared/{template.name} (already there)")
        else:
            shutil.copy(template, target)
            print(f"  created  shared/{template.name}")
    print("\nNext: ask your AI agent to read START_HERE.md and set you up.")


def check():
    required = optional = 0
    for template in sorted(TEMPLATES.iterdir()):
        path = SHARED / template.name
        if not path.exists():
            print(f"shared/{template.name}: not created yet")
            required += 1
            continue
        if path.suffix not in (".md", ".json"):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for kind, question in QUESTION.findall(line):
                if kind == "ASK":
                    required += 1
                    print(f"shared/{path.name}, line {number}: {question}")
                else:
                    optional += 1
    for tool, use in (("pdflatex", "build CVs"), ("pdfinfo", "check CVs"), ("pdftotext", "check CVs")):
        if not shutil.which(tool):
            print(f"Not installed: {tool} (needed to {use}; see Requirements in README.md)")
    print(f"\n{required} required and {optional} optional answers left." if required or optional else "\nSetup is complete.")
    return 1 if required else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create your private files, or see what's still missing.")
    parser.add_argument("--check", action="store_true", help="list unanswered questions")
    sys.exit(check() if parser.parse_args().check else create())
