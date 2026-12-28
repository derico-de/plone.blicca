"""The small text format of the data files, as Plate nodes or as HTML.

Paragraphs are separated by blank lines. A line may start with ``## `` for a
heading, ``- `` or ``1. `` for a list item, ``| `` for a table row, and ``? ``
for a toggle whose answer is the indented line below it. ``**bold**`` and
``[label](path/in/the/site)`` or ``[label](https://example.org)`` work inside a line.
"""

import re
from html import escape


INLINE = re.compile(r"\*\*(?P<bold>.+?)\*\*|\[(?P<label>.+?)\]\((?P<path>.+?)\)")
ORDERED = re.compile(r"\d+\. ")


def leaf(text, **marks):
    return {"text": text, **marks}


def node(kind, children, **settings):
    children = [leaf(children)] if isinstance(children, str) else children
    return {"type": kind, "children": children, **settings}


def bullet(text, style="disc"):
    return node("p", text, indent=1, listStyleType=style)


def table(rows):
    """The first row is the header."""
    return node(
        "table",
        [
            node(
                "tr",
                [node("td" if index else "th", [node("p", cell)]) for cell in cells],
            )
            for index, cells in enumerate(rows)
        ],
    )


def _pieces(text):
    end = 0
    for match in INLINE.finditer(text):
        if match.start() > end:
            yield "text", text[end : match.start()], None
        if match["bold"]:
            yield "bold", match["bold"], None
        else:
            yield "link", match["label"], match["path"]
        end = match.end()
    if end < len(text):
        yield "text", text[end:], None


def to_plate(text, link):
    """Turn ``text`` into Plate nodes; ``link`` maps a link target to a URL."""

    def inline(line):
        nodes = []
        for kind, value, path in _pieces(line):
            if kind == "link":
                # Plate keeps a text leaf on both sides of an inline element.
                nodes += [leaf("")] if not nodes else []
                nodes += [node("a", value, url=link(path)), leaf("")]
            else:
                nodes.append(leaf(value, bold=True) if kind == "bold" else leaf(value))
        return nodes or [leaf("")]

    nodes, rows, lines = [], [], []

    def flush():
        if rows:
            nodes.append(table([[inline(cell) for cell in row] for row in rows]))
            rows.clear()
        if lines:
            nodes.append(node("p", inline("\n".join(lines))))
            lines.clear()

    for line in text.strip().splitlines():
        if line.startswith("| "):
            rows.append([cell.strip() for cell in line.strip("| ").split(" | ")])
            continue
        special = _special_line(line, inline)
        if special or not line.strip():
            flush()
            nodes += [special] if special else []
        else:
            lines.append(line)
    flush()
    return nodes


def _special_line(line, inline):
    if line.startswith("## "):
        return node("h2", inline(line[3:]))
    if line.startswith("- "):
        return node("p", inline(line[2:]), indent=1, listStyleType="disc")
    if match := ORDERED.match(line):
        return node("p", inline(line[match.end() :]), indent=1, listStyleType="decimal")
    if line.startswith("? "):
        return node("toggle", inline(line[2:]))
    if line.startswith("  "):
        return node("p", inline(line.strip()), indent=1)
    return None


def to_html(paragraphs, link):
    """The paragraphs of a News Item or an Event, which store rich text."""

    def inline(line):
        for kind, value, path in _pieces(line):
            value = escape(value, quote=False)
            if kind == "link":
                yield f'<a href="{link(path)}">{value}</a>'
            else:
                yield f"<strong>{value}</strong>" if kind == "bold" else value

    return "\n".join(f"<p>{''.join(inline(paragraph))}</p>" for paragraph in paragraphs)
