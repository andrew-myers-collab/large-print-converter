"""Command line interface."""
import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass

from . import checks, color, css, markdown, plaintext, render, sampledata


@dataclass
class Result:
    html: str
    findings: list
    ratio: float
    fg: str
    bg: str


def build(text, fmt="md", preset="standard", spacing="normal", theme="light",
          fg=None, bg=None, font=css.DEFAULT_FONT, title=None, lang="en"):
    """Convert text to HTML and collect findings. Raise ValueError on bad options."""
    tfg, tbg = css.THEMES[theme]
    fg_rgb = color.parse_color(fg or tfg)
    bg_rgb = color.parse_color(bg or tbg)
    css.check_font(font)
    if not re.match(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$", lang):
        raise ValueError("bad language tag: %r" % (lang,))
    markdown_in = fmt == "md"
    if markdown_in:
        blocks = markdown.parse(text)
        html_line = markdown.raw_html_line(text)
    else:
        blocks = plaintext.parse(text, title)
        html_line = None
    findings = checks.check_document(blocks, fg_rgb, bg_rgb, markdown_in, bool(title), html_line)
    shown = blocks
    if markdown_in and title and not any(isinstance(b, markdown.Heading) and b.level == 1
                                         for b in blocks):
        shown = [markdown.Heading(1, [markdown.Text(title)], 0)] + blocks
    html = render.render(shown, preset, spacing, color.to_hex(fg_rgb), color.to_hex(bg_rgb),
                         font, title, lang)
    return Result(html, findings, color.contrast_ratio(fg_rgb, bg_rgb),
                  color.to_hex(fg_rgb), color.to_hex(bg_rgb))


def format_summary(findings):
    s = checks.summary(findings)
    parts = ["%d %s" % (s[k], k) for k in checks.SEVERITIES if s[k]]
    return ", ".join(parts) if parts else "none"


def _text_lines(name, findings):
    return ["%s:%d: %s %-5s %s" % (name, f.line, f.id, f.severity, f.message) for f in findings]


def _read(args):
    fmt = args.input_format or ("txt" if args.input.lower().endswith(".txt") else "md")
    with open(args.input, encoding="utf-8-sig") as f:
        return f.read(), fmt


def _common():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--preset", choices=list(css.PRESETS), default="standard")
    p.add_argument("--spacing", choices=list(css.SPACING), default="normal")
    p.add_argument("--theme", choices=list(css.THEMES), default="light")
    p.add_argument("--fg")
    p.add_argument("--bg")
    p.add_argument("--font", default=css.DEFAULT_FONT)
    p.add_argument("--title")
    p.add_argument("--lang", default="en")
    p.add_argument("--input-format", choices=["md", "txt"])
    return p


def _parser():
    ap = argparse.ArgumentParser(prog="lprint", description="Convert text to large-print HTML.")
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("convert", parents=[_common()], help="write a large-print HTML file")
    c.add_argument("input")
    c.add_argument("--out", required=True)
    k = sub.add_parser("check", parents=[_common()], help="print findings only")
    k.add_argument("input")
    k.add_argument("--format", choices=["text", "json"], default="text")
    ct = sub.add_parser("contrast", help="print the contrast ratio of two colors")
    ct.add_argument("fg")
    ct.add_argument("bg")
    sub.add_parser("presets", help="print the preset table")
    s = sub.add_parser("sample-data", help="write the synthetic sample files")
    s.add_argument("--out", required=True)
    return ap


def _presets():
    lines = ["preset    body  h3-h6    h2    h1   (points)"]
    for name, (b, h3, h2, h1) in css.PRESETS.items():
        lines.append("%-8s %5d %6d %5d %5d" % (name, b, h3, h2, h1))
    lines.append("")
    lines.append("spacing  line height  paragraph  letter  word")
    lines.append("normal   1.5          1.0 em     -       -")
    lines.append("wide     1.5          2.0 em     0.12 em 0.16 em")
    return "\n".join(lines)


def main(argv=None):
    try:
        args = _parser().parse_args(argv)
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    try:
        if args.command == "contrast":
            ratio = color.contrast_ratio(color.parse_color(args.fg), color.parse_color(args.bg))
            print(color.describe(ratio))
            return 0
        if args.command == "presets":
            print(_presets())
            return 0
        if args.command == "sample-data":
            for path in sampledata.write(args.out):
                print("wrote", path)
            return 0
        text, fmt = _read(args)
        res = build(text, fmt, args.preset, args.spacing, args.theme, args.fg, args.bg,
                    args.font, args.title, args.lang)
        name = os.path.basename(args.input)
        if args.command == "convert":
            parent = os.path.dirname(os.path.abspath(args.out))
            os.makedirs(parent, exist_ok=True)
            with open(args.out, "w", encoding="utf-8", newline="\n") as f:
                f.write(res.html)
        if args.command == "check" and args.format == "json":
            print(json.dumps({
                "file": name, "preset": args.preset, "spacing": args.spacing,
                "fg": res.fg, "bg": res.bg, "ratio": round(res.ratio, 2),
                "findings": [asdict(f) for f in res.findings],
                "summary": checks.summary(res.findings),
            }, indent=2))
        else:
            for line in _text_lines(name, res.findings):
                print(line)
            print("findings: " + format_summary(res.findings))
            if args.command == "convert":
                print("wrote " + args.out)
        return 1 if checks.summary(res.findings)["ERROR"] else 0
    except (ValueError, OSError, UnicodeDecodeError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
