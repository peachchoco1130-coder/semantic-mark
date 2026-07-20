# SemanticMark

SemanticMark is a Codex skill and deterministic renderer that turns standard Markdown plus a small set of semantic annotations into responsive, self-contained HTML.

The generated page works offline. It does not depend on CDNs, web fonts, external stylesheets, or JavaScript.

> **Work in progress:** the core renderer is usable, while the visual system is still evolving. The project is actively collecting and testing styles for long-form reading, semantic emphasis, and project presentations.

## Use cases

- Turn Markdown notes and documents into shareable offline pages.
- Present a project's context, process, decisions, and outcomes with clearer visual rhythm.
- Add semantic emphasis without replacing editable Markdown with handwritten HTML.

## Semantic annotations

```markdown
This is ==important== and ~wavy{worth noticing}.

:::hero
# Create with
# clearer meaning.
@tag[lime]{offline}
@tag[pink]{semantic}
@tag[blue]{responsive}
:::
```

- `==important text==` adds semantic highlighted emphasis.
- `~wavy{important text}` adds semantic wavy emphasis.
- `:::hero` creates a poster-style headline with up to four floating tags.

The renderer also supports common Markdown headings, paragraphs, emphasis, links, images, blockquotes, lists, inline and fenced code, tables, strikethrough, and task lists.

## Render a document

```bash
python3 scripts/render.py note.md
python3 scripts/render.py note.md --output preview.html
printf '%s' '# Title' | python3 scripts/render.py --stdin --output preview.html
python3 scripts/render.py --text '# Title' --output preview.html
```

The renderer refuses to replace an existing output file unless `--force` is supplied explicitly. Use `--title` to override the browser title.

## Install as a Codex skill

Clone or copy this repository into your Codex skills directory as `semantic-mark`, then restart Codex if needed:

```bash
git clone https://github.com/peachchoco1130-coder/semantic-mark.git ~/.codex/skills/semantic-mark
```

## Verify

Run the renderer tests:

```bash
python3 scripts/test_render.py
```

When the Codex system skill validator is available, run it from the repository root:

```bash
python3 ../.system/skill-creator/scripts/quick_validate.py .
```

## Project structure

- `SKILL.md` — Codex workflow and rendering rules
- `scripts/render.py` — deterministic Markdown and SemanticMark renderer
- `scripts/test_render.py` — renderer test suite
- `assets/theme.css` — bundled offline presentation theme
- `agents/openai.yaml` — skill metadata

## Current limits

SemanticMark annotations are not nested. Malformed or unclosed annotations are preserved as literal source text, and annotations inside code spans or fenced code blocks are not interpreted.
