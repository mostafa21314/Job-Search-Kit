"""Build one tailored CV as a PDF and check it.

    python build_cv.py my_selection.json

The selection file says which approved content goes on this CV. The content
itself comes from shared/cv_content.json. Every bullet must also appear,
word for word, in the approved part of shared/Evidence_Bank.md, so nothing
unapproved can end up on a CV.

Needs LaTeX (pdflatex) and Poppler (pdfinfo, pdftotext). Python standard
library only. See examples/ for a full working example.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[2]
APPROVED = re.compile(r"<!-- APPROVED START -->(.*?)<!-- APPROVED END -->", re.S)
PAGE_HEIGHT = {"letter": 792, "a4": 842}
BOTTOM_MARGIN = 25

SPECIAL = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"$\sim$", "^": r"\textasciicircum{}",
    "–": "--", "—": "---", "’": "'", "‘": "`", "“": "``", "”": "''",
    "≥": r"$\geq$", "≤": r"$\leq$", "→": r"$\rightarrow$", "×": r"$\times$",
}


class KitError(Exception):
    """A problem the user can fix. Printed without a traceback."""


def tex(text):
    """Escape plain text for LaTeX and turn **bold** into bold."""
    out = []
    for index, part in enumerate(str(text).split("**")):
        escaped = "".join(SPECIAL.get(char, char) for char in part)
        escaped = re.sub(r'"([^"]*)"', r"``\1''", escaped)
        out.append(r"\textbf{" + escaped + "}" if index % 2 else escaped)
    return "".join(out)


def link(url, label):
    if not url:
        return label
    for char in "%#&":
        url = url.replace(char, "\\" + char)
    return r"\href{" + url + "}{" + label + "}"


def plain(text):
    """Text as it reads on the page, for comparing."""
    text = str(text).replace("**", "").replace("---", "—").replace("--", "–")
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", text).strip()


def load(path, what):
    if not path.exists():
        raise KitError(f"Can't find {what}: {path}\nRun the setup first (START_HERE.md, step 1).")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise KitError(f"{path.name} isn't valid JSON: line {exc.lineno}, {exc.msg}")


def pick(items, key, where):
    for item in items:
        if item.get("key") == key:
            return item
    known = ", ".join(item.get("key", "?") for item in items) or "none"
    raise KitError(f'There is no "{key}" in {where}. Available: {known}')


def pick_bullets(entry, keys):
    bullets = entry.get("bullets", {})
    missing = [key for key in keys if key not in bullets]
    if missing:
        raise KitError(f'"{entry["key"]}" has no bullet {missing}. Available: {", ".join(bullets)}')
    return [bullets[key] for key in keys]


def check_approved(bullets, evidence_path):
    if not evidence_path.exists():
        raise KitError(f"Can't find the Evidence Bank: {evidence_path}")
    match = APPROVED.search(evidence_path.read_text(encoding="utf-8"))
    if not match:
        raise KitError("The Evidence Bank has lost its APPROVED START / APPROVED END markers. "
                       "Put them back from templates/Evidence_Bank.md.")
    approved = {plain(line.strip().lstrip("-").strip())
                for line in match.group(1).splitlines()}
    return [bullet for bullet in bullets if plain(bullet) not in approved]


def bullet_list(bullets):
    lines = "".join("        \\resumeItem{" + tex(bullet) + "}\n" for bullet in bullets)
    return "      \\resumeItemListStart\n" + lines + "      \\resumeItemListEnd\n" if bullets else ""


def wrap(title, body):
    return ("\\section{" + tex(title) + "}\n  \\resumeSubHeadingListStart\n"
            + body + "  \\resumeSubHeadingListEnd\n\n")


def header(person):
    links = " $|$ ".join(link(item["url"], tex(item.get("text") or re.sub(r"^https?://(www\.)?", "", item["url"])))
                         for item in person.get("links", []))
    left = " $|$ ".join(filter(None, [tex(person.get("location", "")), links]))
    email = person["email"]
    return ("\\begin{tabular*}{\\textwidth}{l@{\\extracolsep{\\fill}}r}\n"
            "  \\textbf{\\Large " + tex(person["name"]) + "} & " + link("mailto:" + email, tex(email)) + " \\\\\n"
            "  " + left + " & " + tex(person.get("phone", "")) + " \\\\\n"
            "\\end{tabular*}\n\n")


def section(name, content, chosen, used):
    """Return the LaTeX for one section and record the bullets it uses."""
    titles = content.get("section_titles", {})
    if name == "education":
        body = ""
        for key in chosen.get("education", [item["key"] for item in content.get("education", [])]):
            item = pick(content.get("education", []), key, "education")
            body += ("    \\resumeSubheading\n      {" + tex(item["school"]) + "}{" + tex(item["dates"]) + "}\n      {"
                     + tex(item["degree"]) + "}{" + tex(item.get("location", "")) + "}\n")
        return wrap(titles.get(name, "Education"), body)
    if name == "skills":
        rows = " \\\\\n".join("     \\textbf{" + tex(label) + "}{: " + tex(value) + "}"
                              for label, value in chosen.get("skills", {}).items())
        return ("\\section{" + tex(titles.get(name, "Skills")) + "}\n \\begin{itemize}[leftmargin=0.15in, label={}]\n"
                "    \\small{\\item{\n" + rows + "\n    }}\n \\end{itemize}\n\n") if rows else ""
    if name in ("experience", "leadership"):
        body = ""
        for key, bullet_keys in chosen.get(name, []):
            item = pick(content.get(name, []), key, name)
            bullets = pick_bullets(item, bullet_keys)
            used += bullets
            stack = item.get("stack")
            body += ("    \\resumeJob" + ("" if stack else "Plain") + "\n      {" + tex(item["title"] + " -- " + item["company"])
                     + "}{" + tex(item["dates"]) + "}\n" + ("      {" + tex(stack) + "}\n" if stack else "") + bullet_list(bullets))
        return wrap(titles.get(name, name.capitalize()), body) if body else ""
    if name == "projects":
        body = ""
        for key, bullet_keys in chosen.get(name, []):
            item = pick(content.get(name, []), key, name)
            bullets = pick_bullets(item, bullet_keys)
            used += bullets
            title = link(item.get("url"), "\\textbf{" + tex(item["name"]) + "}")
            stack = " $|$ \\emph{" + tex(item["stack"]) + "}" if item.get("stack") else ""
            body += "    \\resumeProjectHeading\n      {" + title + stack + "}{" + tex(item["dates"]) + "}\n" + bullet_list(bullets)
        return wrap(titles.get(name, "Projects"), body) if body else ""
    if name == "awards":
        body = ""
        for key in chosen.get(name, []):
            item = pick(content.get(name, []), key, name)
            body += "    \\resumeAward{" + tex(item["text"]) + "}{" + tex(item.get("date", "")) + "}\n"
        return wrap(titles.get(name, "Awards & Honors"), body) if body else ""
    if name == "publications":
        texts = [pick(content.get(name, []), key, name)["text"] for key in chosen.get(name, [])]
        return ("\\section{" + tex(titles.get(name, "Selected Publications")) + "}\n" + bullet_list(texts) + "\n") if texts else ""
    raise KitError(f'Unknown section "{name}". Use education, skills, experience, projects, awards, publications or leadership.')


def run(command, cwd=None):
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def check_pdf(pdf, log, bullets, paper, max_pages):
    """Return a list of problems with the finished page."""
    problems = []
    pages = int(re.search(r"Pages:\s+(\d+)", run(["pdfinfo", str(pdf)]).stdout).group(1))
    if pages > max_pages:
        problems.append(f"{pages} pages, but the limit is {max_pages}. Remove a bullet or a project.")
    overfull = log.count("Overfull \\hbox")
    if overfull:
        problems.append(f"{overfull} line(s) run past the margin. Shorten a heading, skills line or award.")
    lowest = max((float(y) for y in re.findall(r'yMax="([0-9.]+)"', run(["pdftotext", "-bbox", str(pdf), "-"]).stdout)), default=0)
    if lowest > PAGE_HEIGHT[paper] - BOTTOM_MARGIN:
        problems.append("The text runs too close to the bottom of the page.")
    endings = [plain(bullet) for bullet in bullets]
    for line in run(["pdftotext", "-layout", str(pdf), "-"]).stdout.splitlines():
        line = plain(line)
        if 0 < len(line.split()) <= 3 and "•" not in line and any(end.endswith(" " + line) for end in endings):
            problems.append(f'A bullet leaves only "{line}" on its last line. Tighten the wording (and get it approved).')
    return pages, problems


def main():
    parser = argparse.ArgumentParser(description="Build and check one tailored CV.")
    parser.add_argument("selection", type=Path, help="JSON file listing what goes on this CV")
    parser.add_argument("--content", type=Path, default=KIT / "shared" / "cv_content.json")
    parser.add_argument("--evidence", type=Path, default=KIT / "shared" / "Evidence_Bank.md")
    parser.add_argument("--out", type=Path, default=Path.cwd(), help="folder for the PDF and .tex")
    parser.add_argument("--overwrite", action="store_true", help="replace an existing CV with the same name")
    args = parser.parse_args()

    content, chosen = load(args.content, "your CV content"), load(args.selection, "the selection file")
    if "[[" in json.dumps(content.get("person", {})):
        raise KitError("Your name and contact details in cv_content.json aren't filled in yet. Finish the setup first.")
    name = chosen["name"]
    if not re.fullmatch(r"[\w.-]+", name):
        raise KitError("The CV name can only use letters, digits, _ . and - (no spaces).")
    paper = chosen.get("paper", content.get("paper", "letter"))
    if paper not in PAGE_HEIGHT:
        raise KitError('"paper" must be letter or a4.')

    used = []
    order = chosen.get("sections", ["education", "skills", "experience", "projects", "awards"])
    body = "".join(section(part, content, chosen, used) for part in order)
    unapproved = check_approved(used, args.evidence)
    if unapproved:
        raise KitError("These bullets aren't in the approved part of the Evidence Bank, word for word:\n- " + "\n- ".join(unapproved))

    args.out.mkdir(parents=True, exist_ok=True)
    tex_file, pdf_file = args.out / f"{name}.tex", args.out / f"{name}.pdf"
    if not args.overwrite and (tex_file.exists() or pdf_file.exists()):
        raise KitError(f"{name} already exists in {args.out}. Pick another name, or add --overwrite.")
    document = (HERE / "head.tex").read_text(encoding="utf-8").replace("@@PAPER@@", paper + "paper")
    document += header(content["person"]) + body + "\\end{document}\n"
    tex_file.write_text(document, encoding="utf-8")

    missing = [tool for tool in ("pdflatex", "pdfinfo", "pdftotext") if not shutil.which(tool)]
    if missing:
        raise KitError(f"Saved {tex_file.name}, but couldn't make or check the PDF. Not installed: {', '.join(missing)}.\n"
                       "See Requirements in README.md, or upload the .tex file to a LaTeX website.")
    with tempfile.TemporaryDirectory() as scratch:
        shutil.copy(tex_file, scratch)
        run(["pdflatex", "-interaction=nonstopmode", tex_file.name], cwd=scratch)
        log = (Path(scratch) / f"{name}.log").read_text(encoding="utf-8", errors="replace")
        built = Path(scratch) / f"{name}.pdf"
        errors = [line for line in log.splitlines() if line.startswith("!")]
        if errors or not built.exists():
            raise KitError("LaTeX couldn't build the page:\n" + "\n".join(errors[:5] or ["see the .tex file"]))
        shutil.copy(built, pdf_file)

    pages, problems = check_pdf(pdf_file, log, used, paper, int(chosen.get("max_pages", 1)))
    print(f"Built {pdf_file} ({pages} page{'s' if pages != 1 else ''}, {len(used)} approved bullets)")
    for problem in problems:
        print("FIX:", problem)
    if not problems:
        print("All checks passed. Now look at the page yourself before sending it.")
    return 1 if problems else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KitError as error:
        sys.exit(f"Stopped: {error}")
