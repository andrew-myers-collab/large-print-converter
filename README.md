# large-print-converter

[![ci](https://github.com/andrew-myers-collab/large-print-converter/actions/workflows/ci.yml/badge.svg)](https://github.com/andrew-myers-collab/large-print-converter/actions/workflows/ci.yml)

People with low vision often get notices and handouts in small print, and a large-print copy made by hand is slow and easy to get wrong. `lprint` converts Markdown or plain text into one large-print HTML file with font size and spacing presets. It checks the text-to-background contrast ratio with the WCAG 2.2 formula. It also reports heading and link problems that make a document hard to use. Python 3, standard library only.

## Quick start

```
python demo.py
python -m lprint convert demo_out/clean_notice.md --out notice.html --preset large
python -m lprint check demo_out/planted_handout.md
python -m lprint contrast "#777777" "#FFFFFF"
python -m unittest discover -s tests -t .
```

Open the HTML file in a browser and print it.

## Sample output

```
$ python demo.py
clean_notice.md      standard light   ratio 21.00:1  findings: none
clean_notice.md      xlarge   yellow  ratio 19.56:1  findings: none
planted_handout.md   standard light   findings: 3 ERROR, 7 WARN, 2 INFO
contrast #777777 on #FFFFFF: 4.48:1  LP030 ERROR below 4.5:1
Open demo_out/clean_notice.standard.html in a browser and print it.

$ python -m lprint check sample_data/planted_handout.md
planted_handout.md:5: LP011 WARN  more than one H1 heading
planted_handout.md:13: LP021 WARN  link text "click here" does not say where the link goes
...
```

Commands: `convert INPUT --out FILE.html`, `check INPUT [--format text|json]`, `contrast FG BG`, `presets`, `sample-data --out DIR`.
Options for `convert` and `check`: `--preset standard|large|xlarge`, `--spacing normal|wide`, `--theme light|dark|yellow`, `--fg`, `--bg`, `--font`, `--title`, `--lang`, `--input-format md|txt`.
Exit codes: 0 no ERROR finding, 1 at least one ERROR (`convert` still writes the file), 2 usage error, unreadable input, or bad color.

## Presets and spacing

Sizes are in points. Print CSS uses `pt`. Screen CSS uses `px = pt * 4/3`.

| preset | body | h3-h6 | h2 | h1 |
|---|---|---|---|---|
| standard | 18 | 20 | 22 | 24 |
| large | 24 | 26 | 28 | 32 |
| xlarge | 30 | 32 | 36 | 40 |

The 18 pt body minimum and the 20 and 22 pt heading steps follow large print guidelines from the American Printing House for the Blind and the American Council of the Blind. The larger steps are this tool's own choice.

| spacing | line height | paragraph | letter | word |
|---|---|---|---|---|
| normal | 1.5 | 1.0 em | - | - |
| wide | 1.5 | 2.0 em | 0.12 em | 0.16 em |

The `wide` values are the WCAG 2.2 success criterion 1.4.12 text spacing values. The line spacing value is not confirmed from the APH guidance.

Themes: `light` #000000 on #FFFFFF, `dark` #FFFFFF on #000000, `yellow` #FFFF00 on #000000. Default font: `Verdana, Tahoma, Arial, Helvetica, sans-serif`.

## Supported Markdown

- ATX headings `#` to `######` (a space after the `#` marks is required).
- Paragraphs (lines join until a blank line).
- Lists: `-`, `*`, `+` bullets and `1.` or `1)` numbers, one level of nesting by 2 to 4 spaces.
- Block quotes (`>`), horizontal rules (3 or more `-`, `*`, or `_`), fenced code (three backticks).
- Inline: `**strong**`, `*em*` or `_em_` (shown as bold), `` `code` ``, `[text](url)`, `<https://...>`, `![alt](src)`, and backslash escapes.
- Raw HTML is escaped and shown as text.

Plain text: paragraphs split by blank lines. Single line ends become spaces. `--title` becomes the H1. With Markdown, `--title` sets the page title and adds an H1 only when the document has none.

Images are never embedded. Each image becomes a bordered paragraph `[Image: alt]`. A link with a disallowed URL scheme is shown as plain text.

## Checks

| ID | Severity | Check |
|---|---|---|
| LP010 | WARN | No H1 and no `--title` (Markdown only) |
| LP011 | WARN | More than one H1 |
| LP012 | WARN | Heading level jumps by more than one |
| LP013 | ERROR | Empty heading |
| LP014 | WARN | Same heading text at the same level twice in a row |
| LP020 | ERROR | Empty link text |
| LP021 | WARN | Vague link text ("click here", "more", "details", and similar) |
| LP022 | WARN | Link text is a bare URL longer than 40 characters |
| LP023 | WARN | Same link text points to different URLs |
| LP024 | ERROR | URL scheme is not http, https, mailto, tel, relative, or `#anchor` |
| LP025 | WARN | Image with empty alt text |
| LP030 | ERROR | Contrast ratio below 4.5:1 |
| LP031 | WARN | Contrast ratio below 7:1 |
| LP040 | WARN | Text of 3 or more words in all upper case |
| LP041 | INFO | Emphasis is shown as bold (once per file) |
| LP050 | INFO | Raw HTML in the input is shown as text (once per file) |

Findings sort by line, then ID. Findings for the whole file (LP010, LP030, LP031) use line 0.

## Contrast math

WCAG 2.2 relative luminance: for each channel, `c = v/255`. Then `c_lin = c/12.92` if `c <= 0.04045`, else `((c+0.055)/1.055)^2.4`. Then `L = 0.2126 R + 0.7152 G + 0.0722 B`. The ratio is `(L1 + 0.05) / (L2 + 0.05)`, with L1 the lighter color. The tool shows 2 decimals and compares thresholds on the unrounded value.

| level | minimum ratio |
|---|---|
| AA large text | 3:1 |
| AA normal text, AAA large text | 4.5:1 |
| AAA normal text | 7:1 |

All text in these presets is 18 pt or more, which WCAG counts as large text (minimum 3:1, enhanced 4.5:1). The tool asks for more on purpose: it reports an ERROR below 4.5:1 and a WARN below 7:1, because large-print readers often have low contrast sensitivity.

## Printing tips

Print at 100 % scale. Do not choose "fit to page" or "shrink to fit", because that makes the text smaller than the preset. Turn on "background graphics" for the dark and yellow themes.

## Design notes

- One self-contained HTML file with an inline `<style>`. No script, web font, or external image. Output is deterministic (no date).
- Left aligned text, no justification, no hyphenation, no italic. Links stay underlined in the text color.
- All text goes through `html.escape`. The font stack and language tag are validated, so they cannot break out of the style or tag.
- The parser is line based and small on purpose. It builds a block list, and the checks and the renderer both read that list.

## Limits

- Markdown subset only. No tables, footnotes, or lists nested deeper than one level.
- No PDF, DOCX, EPUB, or braille output. No HTML input.
- No image resize or embedding. No readability scores, spell check, or folder batch mode.

All data is synthetic. The tool checks the items listed; it does not make a document accessible or compliant on its own. Ask the readers what works for them.

## References

- W3C WCAG 2.2: contrast ratio and relative luminance (SC 1.4.3, 1.4.6), text spacing (SC 1.4.12), link purpose (SC 2.4.4), headings and labels (SC 2.4.6).
- American Printing House for the Blind, large print guidelines.
- American Council of the Blind, large print guidelines (adopted May 2025).
