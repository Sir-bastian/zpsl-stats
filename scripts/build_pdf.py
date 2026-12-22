"""Turn a Markdown document into a printable PDF.

Usage:
    python scripts/build_pdf.py docs/DEVELOPMENT_GUIDE.md
    python scripts/build_pdf.py docs/DEVELOPMENT_GUIDE.md -o some/other/place.pdf

The Markdown file is always the "master copy". The PDF is generated from it, so
whenever the Markdown changes, re-run this script and commit both files.

Needs the packages in requirements-dev.txt (markdown, weasyprint). WeasyPrint
also needs the Pango text library from the operating system; on Ubuntu/WSL that
is already installed, or `sudo apt install libpango-1.0-0` adds it.
"""

import argparse
import re
from datetime import date
from pathlib import Path

import markdown
from weasyprint import HTML

# Colour emoji need a special font that most servers don't have, so we swap the
# few emoji we use for plain symbols that the standard DejaVu font can draw.
EMOJI_REPLACEMENTS = {
    "✅": "✔",
    "❌": "✘",
    "🔒 ": "",
    "⚽ ": "",
    " 🎉": "",
    "🎉": "",
}

CSS = """
@page {
    size: A4;
    margin: 18mm 16mm 20mm 16mm;
    @bottom-center {
        content: "__TITLE__ · page " counter(page) " of " counter(pages);
        font-family: "DejaVu Sans", sans-serif;
        font-size: 8pt;
        color: #777;
    }
}
li.task { list-style: none; margin-left: -12pt; }
body { font-family: "DejaVu Sans", sans-serif; font-size: 9.5pt; line-height: 1.45; color: #1a1a1a; }
h1 { font-size: 20pt; color: #b30000; border-bottom: 3px solid #f1b434; padding-bottom: 4pt; }
h2 { font-size: 14pt; color: #1a1a1a; border-bottom: 1px solid #ccc; padding-bottom: 2pt;
     margin-top: 18pt; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #b30000; margin-top: 14pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 8.5pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #1a1a1a; color: #fff; text-align: left; }
th, td { border: 1px solid #ccc; padding: 4pt 6pt; vertical-align: top; }
tr:nth-child(even) td { background: #f6f6f6; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.5pt; background: #f1f1f1; padding: 0 2pt; }
pre { background: #f4f4f4; border-left: 3px solid #f1b434; padding: 6pt 8pt; font-size: 8pt;
      white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
blockquote { border-left: 4px solid #b30000; margin: 8pt 0; padding: 4pt 10pt; background: #fff6f6; }
a { color: #b30000; text-decoration: none; }
ul { padding-left: 16pt; }
li { margin: 2pt 0; }
hr { border: none; border-top: 1px solid #ddd; margin: 14pt 0; }
.generated { font-size: 8pt; color: #777; margin-bottom: 12pt; }
"""


LIST_ITEM = re.compile(r"^\s*([-*+]|\d+\.) ")


def add_blank_lines_before_lists(text: str) -> str:
    """GitHub shows a list even when it comes straight after a paragraph line.
    Python-Markdown needs an empty line first, so we add one."""
    lines, in_code = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
        previous = lines[-1] if lines else ""
        if (
            not in_code
            and LIST_ITEM.match(line)
            and previous.strip()
            and not LIST_ITEM.match(previous)
            and not previous.startswith((" ", "\t", "|"))
        ):
            lines.append("")
        lines.append(line)
    return "\n".join(lines)


def markdown_to_html(text: str) -> str:
    for emoji, plain in EMOJI_REPLACEMENTS.items():
        text = text.replace(emoji, plain)
    text = add_blank_lines_before_lists(text)
    html = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        extension_configs={"toc": {"slugify": github_slug}},
    )
    # GitHub-style task boxes: "- [ ] task" / "- [x] task" become ☐ / ☑ without a bullet.
    html = re.sub(r"<li>\s*\[ \]\s*", '<li class="task">☐ ', html)
    html = re.sub(r"<li>\s*\[[xX]\]\s*", '<li class="task">☑ ', html)
    return html


def github_slug(value: str, separator: str = "-") -> str:
    """Make heading anchors the same way GitHub does, so '#1-the-big-picture' links work."""
    value = value.strip().lower()
    value = re.sub(r"[^\w\- ]", "", value)
    return value.replace(" ", separator)


def document_title(text: str, fallback: str) -> str:
    """The first '# Heading' line is used as the title in the page footer."""
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip().replace('"', "'")
    return fallback


def build(source: Path, output: Path) -> None:
    text = source.read_text(encoding="utf-8")
    title = document_title(text, source.stem)
    body = markdown_to_html(text)
    css = CSS.replace("__TITLE__", title)
    page = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>{title}</title><style>{css}</style></head><body>"
        f"<p class='generated'>Generated from {source.as_posix()} on {date.today():%d %B %Y}. "
        "The Markdown file is the master copy.</p>"
        f"{body}</body></html>"
    )
    HTML(string=page, base_url=str(source.parent)).write_pdf(output)
    print(f"Wrote {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="Markdown file to convert")
    parser.add_argument("-o", "--output", type=Path, help="PDF path (default: same name, .pdf)")
    args = parser.parse_args()
    build(args.source, args.output or args.source.with_suffix(".pdf"))


if __name__ == "__main__":
    main()
