---
name: semantic-mark
description: Render standard Markdown and SemanticMark visual annotations into polished, responsive, self-contained HTML. Use when Codex needs to turn pasted Markdown or a local .md file into an offline HTML preview, apply semantic emphasis such as ==highlight== or ~wavy{underlined text}, or adjust the bundled HTML presentation theme.
---

# SemanticMark

Render Markdown with the bundled deterministic script. Preserve the source Markdown unless the user explicitly requests edits.

## Render content

Use `scripts/render.py` with exactly one input mode:

```bash
python3 scripts/render.py note.md
python3 scripts/render.py note.md --output preview.html
printf '%s' '# Title' | python3 scripts/render.py --stdin --output preview.html
python3 scripts/render.py --text '# Title' --output preview.html
```

Resolve `scripts/render.py` relative to this skill directory when invoking it outside the skill folder. Report the absolute output path after rendering.

The renderer refuses to replace an existing file. Pass `--force` only when the user has authorized replacing that exact output. Use `--title` when the requested browser title differs from the first Markdown heading or source filename.

## Supported syntax

Support standard Markdown headings, paragraphs, emphasis, strong text, links, images, blockquotes, horizontal rules, ordered and unordered lists, nested lists, inline code, fenced code blocks, tables, strikethrough, and task lists.

Support these SemanticMark annotations:

- `==important text==` renders semantic highlighted emphasis.
- `~wavy{important text}` renders semantic wavy emphasis.
- A `:::hero` block renders a poster-style headline with floating semantic tags:

```markdown
:::hero
# 创造一个
# 更好的世界。
@tag[lime]{合乎伦理}
@tag[pink]{精致}
@tag[green]{带来改变}
@tag[yellow]{源于自然}
:::
```

Use one or more `#` title lines and up to four tags. Choose tag colors from `lime`, `pink`, `green`, `yellow`, `blue`, and `coral`.

Treat malformed or unclosed annotations and hero blocks as literal source text. Do not place annotations inside code spans or fenced code blocks. Avoid nesting SemanticMark annotations in this version.

## Adjust presentation

Edit `assets/theme.css` only when the user requests a persistent theme change. Keep semantic HTML classes separate from their visual treatment: `.semantic-highlight` and `.semantic-wavy` express meaning while CSS controls appearance.

Keep generated HTML self-contained and offline-capable. Do not introduce CDNs, web fonts, external stylesheets, or JavaScript. Re-render a representative Markdown document after theme changes.

## Verify changes

Run:

```bash
python3 scripts/test_render.py
python3 ../.system/skill-creator/scripts/quick_validate.py .
```

Open or inspect the generated HTML when a visual change is requested.
