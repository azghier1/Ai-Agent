"""Assemble docs/p3/sections/*.md into the P3 report (docs/p3/CS3354_P3_Group1.pdf).

Run from the repository root:
    pip install markdown
    VIDEO_URL="https://utdallas.box.com/..." python docs/p3/build_pdf.py            # draft: lists gaps
    VIDEO_URL="https://utdallas.box.com/..." python docs/p3/build_pdf.py --final    # refuses to build with gaps
Needs Google Chrome (or Chromium); it prints the HTML to PDF headlessly.

Sections 8 and 9 are collected from one file per member, docs/p3/sections/8-9-<name>.md
(copy 8-9-TEMPLATE.md): the text under "## 8 <Name>" becomes that member's section 8 entry,
and the table row under "## 9" becomes their row in the AI-use log.
"""

import datetime
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SECTIONS = HERE / "sections"
OUT_HTML = HERE / "CS3354_P3_Group1.html"
OUT_PDF = HERE / "CS3354_P3_Group1.pdf"
REPO = "https://github.com/azghier1/Ai-Agent"

# Template order. Each entry is a file, or a list of files that together make one section.
ORDER = [
    "0-records.md", "1-summary.md", "2-scope.md", "3-system.md",
    ["4-1-to-4-4-testing.md", "4-5-to-4-7-quality.md"],
    "5-traceability.md", "6-limitations.md", "7-demo.md",
    "@members",                      # sections 8 and 9, built from 8-9-*.md
    "appendix-b.md", "appendix-c.md",
]

MEMBERS = [  # name, NetID, GitHub username, file stem for 8-9-<stem>.md
    ("John Bramlet", "dal222463", "JohnDavid-B", "john"),
    ("Erik Sandoval", "eas220006", "ErikS11", "erik"),
    ("Ahmad Zghier", "dal901977", "azghier1", "ahmad"),
    ("Zaid Abusamra", "dal304926", "zabusamra1", "zaid"),
    ("Daniel Habib", "dxh230020", "danielrhabib", "daniel"),
    ("Omor Igiehon", "ooi180001", "OmiIgi", "omor"),
]

PLACEHOLDER = re.compile(r"\[(?:TBD|TODO|NOT [A-Z ]+|COUNTS|PR #\[?n\]?|Member \d|placeholder)\]|Your Name|"
                         r"Example . delete|before the team assembles|still need(?:s)? reconciliation|should be checked for", re.I)

CSS = """
@page { size: Letter; margin: 0.8in 0.75in; }
body { font: 10.5pt/1.45 "Helvetica Neue", Arial, sans-serif; color: #1d2125; }
h1 { font-family: Georgia, serif; color: #1f3864; border-bottom: 2px solid #1f3864; padding-bottom: 4px;
     font-size: 20pt; margin-top: 28px; }
h1.cover-title { border: none; font-size: 26pt; margin: 0 0 2px; }
.newpage { page-break-before: always; }
h2 { font-family: Georgia, serif; color: #1f3864; font-size: 14pt; margin-top: 18px; }
h3 { color: #2e74b5; font-size: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 9.5pt; }
tr { page-break-inside: avoid; }
th { background: #dbe5f1; color: #1f3864; text-align: left; }
th, td { border: 1px solid #bfbfbf; padding: 4px 6px; vertical-align: top; }
img { max-width: 100%; max-height: 7.5in; display: block; margin: 8px auto; }
code { font-family: Menlo, Consolas, monospace; font-size: 9pt; background: #f2f2f2; padding: 0 3px; }
pre { background: #f2f2f2; padding: 8px; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 8.5pt; }
.cover-sub { color: #2e74b5; font-weight: 600; font-size: 13pt; margin: 0; }
.cover-proj { font-style: italic; color: #555; font-size: 15pt; margin: 2px 0 18px; }
.header { color: #777; font-size: 9pt; text-align: right; margin-top: 0; }
"""


def md(text: str) -> str:
    text = re.sub(r"\]\(\.\./", "](", text)  # images are linked relative to docs/p3/sections
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])


def cover(date: str, video: str) -> str:
    members = "<br>".join(f"{n} · {i}" for n, i, _, _ in MEMBERS)
    handles = "".join(f"<tr><td>{n}</td><td>{g}</td></tr>" for n, _, g, _ in MEMBERS)
    video_cell = f'<a href="{video}">{video}</a>' if video else ""
    return f"""
<p class="header">CE/CS/SE 3354 · Software Engineering · Fall 2026</p>
<p class="cover-sub">Project Deliverable P3</p>
<h1 class="cover-title">Final System, Testing, Report, and Demo</h1>
<p class="cover-proj">LMS AI Agent</p>
<table>
<tr><th>Project title</th><td>LMS AI Agent</td></tr>
<tr><th>Team number and section</th><td>Group 1, section .010</td></tr>
<tr><th>Team members (name · net ID)</th><td>{members}</td></tr>
<tr><th>Repository URL</th><td>{REPO}</td></tr>
<tr><th>Release tag or final commit hash</th><td>p3</td></tr>
<tr><th>Demonstration</th><td>Recorded video: {video_cell}</td></tr>
<tr><th>Document version</th><td>2.0</td></tr>
<tr><th>Date</th><td>{date}</td></tr>
</table>
<table><tr><th>Team member</th><th>GitHub account</th></tr>{handles}</table>
"""


def members_html() -> tuple[str, list[str]]:
    """Build sections 8 and 9 from each member's 8-9-<stem>.md. Returns (html, missing members)."""
    entries, rows, missing = [], [], []
    for name, _, _, stem in MEMBERS:
        f = SECTIONS / f"8-9-{stem}.md"
        if not f.exists():
            missing.append(name)
            continue
        text = f.read_text()
        m8 = re.search(r"^## 8[^\n]*\n(.*?)(?=^## 9|\Z)", text, re.S | re.M)
        m9 = re.search(r"^## 9[^\n]*\n(.*)", text, re.S | re.M)
        text8 = m8.group(1).strip() if m8 else ""
        rows9 = [ln.strip() for ln in (m9.group(1) if m9 else "").splitlines()
                 if ln.strip().startswith("|") and not re.match(r"^\|\s*-", ln.strip())
                 and not re.match(r"^\|\s*Member\s*\|", ln.strip(), re.I)]
        if not text8:
            missing.append(f"{name} (no section 8 text under '## 8 {name}')")
        else:
            entries.append(f"<h3>{name}</h3>" + md(text8))
        if not rows9:
            missing.append(f"{name} (no section 9 row under '## 9')")
        rows += rows9
    table = "| Member | Tool and version | What it was used for | How the output was verified |\n|---|---|---|---|\n"
    html = ('<h1>8 Individual evidence</h1>' + "".join(entries)
            + '<h1>9 AI-use log</h1>' + md(table + "\n".join(rows)))
    return html, missing


def find_chrome() -> str:
    for c in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chrome")]:
        if c and Path(c).exists():
            return c
    sys.exit("Chrome/Chromium not found")


def main():
    final = "--final" in sys.argv
    video = os.getenv("VIDEO_URL", "").strip()
    body, missing = [cover(datetime.date.today().strftime("%B %d, %Y"), video)], []
    first = True
    for item in ORDER:
        if item == "@members":
            html, absent = members_html()
            missing += [n if "(" in n else f"8-9 entry for {n}" for n in absent]
            body.append(html)
            continue
        parts = item if isinstance(item, list) else [item]
        for f in parts:
            if not (SECTIONS / f).exists():
                missing.append(f)
                continue
            part = md((SECTIONS / f).read_text())
            if first:  # section 0 starts on the page after the cover
                part = part.replace("<h1>", '<h1 class="newpage">', 1)
                first = False
            body.append(part)
    html = "\n".join(body)
    leftovers = sorted(set(m.group(0) for m in PLACEHOLDER.finditer(html)))
    empty_rows = len(re.findall(r"<tr>\s*(?:<td>\s*</td>\s*){3,}</tr>", html))
    problems = []
    if not video:
        problems.append("VIDEO_URL is not set (the video link must be on page 1)")
    if missing:
        problems.append("missing: " + ", ".join(missing))
    if leftovers:
        problems.append("placeholders: " + ", ".join(leftovers))
    if empty_rows:
        problems.append(f"{empty_rows} empty table row(s)")
    if final and problems:
        sys.exit("Not building the final PDF.\n  " + "\n  ".join(problems))
    OUT_HTML.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>CS3354 P3 Group 1</title>"
                        f"<style>{CSS}</style></head><body>{html}</body></html>")
    subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    OUT_HTML.unlink()
    print(f"Wrote {OUT_PDF.relative_to(HERE.parent.parent)}")
    for p in problems:
        print("WARNING", p)


if __name__ == "__main__":
    main()
