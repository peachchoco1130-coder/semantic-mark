#!/usr/bin/env python3
"""Render Markdown plus SemanticMark annotations to standalone HTML."""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

try:
    import markdown
    from markdown.extensions import Extension
    from markdown.inlinepatterns import InlineProcessor
except ImportError as exc:  # pragma: no cover - environment-dependent
    raise SystemExit("SemanticMark requires Python package 'markdown' (pip install markdown).") from exc


class ElementInlineProcessor(InlineProcessor):
    def __init__(self, pattern: str, tag: str, class_name: str | None = None):
        super().__init__(pattern)
        self.tag = tag
        self.class_name = class_name

    def handleMatch(self, match, data):  # noqa: N802 - Markdown extension API
        from xml.etree.ElementTree import Element

        element = Element(self.tag)
        if self.class_name:
            element.set("class", self.class_name)
        element.text = match.group(1)
        return element, match.start(0), match.end(0)


class SemanticMarkExtension(Extension):
    def extendMarkdown(self, md):  # noqa: N802 - Markdown extension API
        md.inlinePatterns.register(
            ElementInlineProcessor(r"==([^=\n]+?)==", "mark", "semantic-highlight"),
            "semantic-highlight",
            175,
        )
        md.inlinePatterns.register(
            ElementInlineProcessor(r"~wavy\{([^{}\n]+?)\}", "span", "semantic-wavy"),
            "semantic-wavy",
            174,
        )
        md.inlinePatterns.register(
            ElementInlineProcessor(r"~~([^~\n]+?)~~", "del"),
            "markdown-strikethrough",
            173,
        )


def add_task_lists(rendered: str) -> str:
    pattern = re.compile(r"<li>\s*\[([ xX])\]\s*")
    rendered = pattern.sub(
        lambda m: '<li class="task-list-item"><input type="checkbox" disabled'
        + (" checked" if m.group(1).lower() == "x" else "")
        + "> ",
        rendered,
    )
    return re.sub(
        r"<(ul|ol)>(?=\s*<li class=\"task-list-item\")",
        lambda m: f'<{m.group(1)} class="task-list">',
        rendered,
    )


def wrap_tables(rendered: str) -> str:
    return re.sub(r"(<table>.*?</table>)", r'<div class="table-wrap">\1</div>', rendered, flags=re.S)


def render_hero_blocks(source: str) -> str:
    """Convert valid :::hero blocks to semantic HTML before Markdown parsing."""

    block_pattern = re.compile(r"^:::hero[ \t]*\n(.*?)^:::[ \t]*$", flags=re.M | re.S)
    title_pattern = re.compile(r"^#\s+(.+?)\s*$")
    tag_pattern = re.compile(r"^@tag(?:\[([a-z]+)\])?\{([^{}]+)\}\s*$")
    colors = {"lime", "pink", "green", "yellow", "blue", "coral"}

    def replace(match: re.Match[str]) -> str:
        titles: list[str] = []
        tags: list[tuple[str, str]] = []
        for raw_line in match.group(1).splitlines():
            line = raw_line.strip()
            if not line:
                continue
            title_match = title_pattern.match(line)
            if title_match:
                titles.append(title_match.group(1))
                continue
            tag_match = tag_pattern.match(line)
            if tag_match:
                color = tag_match.group(1) or "pink"
                if color not in colors:
                    return match.group(0)
                tags.append((color, tag_match.group(2)))
                continue
            return match.group(0)

        if not titles or len(tags) > 4:
            return match.group(0)

        title_html = "<br>".join(f"<span>{html.escape(line)}</span>" for line in titles)
        tags_html = "".join(
            f'<span class="hero-tag hero-tag--{color}">{html.escape(label)}</span>'
            for color, label in tags
        )
        return (
            '\n<section class="semantic-hero">'
            '<div class="hero-stage">'
            f'<h1 class="hero-title">{title_html}</h1>'
            f'<div class="hero-tags" aria-label="Title attributes">{tags_html}</div>'
            "</div>"
            "</section>\n"
        )

    return block_pattern.sub(replace, source)


def render_markdown(source: str) -> str:
    rendered = markdown.markdown(
        render_hero_blocks(source),
        extensions=[
            SemanticMarkExtension(),
            "extra",
            "sane_lists",
        ],
        output_format="html5",
    )
    return wrap_tables(add_task_lists(rendered))


def infer_title(source: str, input_path: Path | None) -> str:
    match = re.search(r"^#\s+(.+?)\s*$", source, flags=re.M)
    if match:
        plain = re.sub(r"[*_`~=\[\]{}]", "", match.group(1)).strip()
        if plain:
            return plain
    return input_path.stem if input_path else "SemanticMark Preview"


def build_document(body: str, title: str, css: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>
{css}
  </style>
</head>
<body>
  <main>
{body}
  </main>
</body>
</html>
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("input", nargs="?", type=Path, help="UTF-8 Markdown file")
    group.add_argument("--stdin", action="store_true", help="read Markdown from standard input")
    group.add_argument("--text", help="render Markdown passed directly on the command line")
    parser.add_argument("-o", "--output", type=Path, help="output HTML path")
    parser.add_argument("--title", help="HTML document title")
    parser.add_argument("--force", action="store_true", help="replace an existing output file")
    args = parser.parse_args(argv)
    if not (args.input or args.stdin or args.text is not None):
        parser.error("provide an input Markdown file, --stdin, or --text")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    input_path = args.input.resolve() if args.input else None
    try:
        if input_path:
            source = input_path.read_text(encoding="utf-8")
        elif args.stdin:
            source = sys.stdin.read()
        else:
            source = args.text
    except (OSError, UnicodeError) as exc:
        print(f"error: unable to read input: {exc}", file=sys.stderr)
        return 2

    output = args.output
    if output is None:
        output = input_path.with_suffix(".html") if input_path else Path.cwd() / "semantic-mark-preview.html"
    output = output.resolve()
    if output.exists() and not args.force:
        print(f"error: output already exists: {output} (pass --force to replace it)", file=sys.stderr)
        return 3

    css_path = Path(__file__).resolve().parent.parent / "assets" / "theme.css"
    try:
        css = css_path.read_text(encoding="utf-8")
        document = build_document(render_markdown(source), args.title or infer_title(source, input_path), css)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(document, encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"error: unable to write output: {exc}", file=sys.stderr)
        return 4


    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
