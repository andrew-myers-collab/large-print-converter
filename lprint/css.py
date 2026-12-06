"""Presets, themes, and the inline stylesheet."""

DEFAULT_FONT = "Verdana, Tahoma, Arial, Helvetica, sans-serif"

# preset: (body, h3-h6, h2, h1) in points
PRESETS = {
    "standard": (18, 20, 22, 24),
    "large": (24, 26, 28, 32),
    "xlarge": (30, 32, 36, 40),
}
THEMES = {
    "light": ("#000000", "#FFFFFF"),
    "dark": ("#FFFFFF", "#000000"),
    "yellow": ("#FFFF00", "#000000"),
}
# spacing: (paragraph spacing em, extra rules)
SPACING = {
    "normal": {"para": "1em"},
    "wide": {"para": "2em", "letter": "0.12em", "word": "0.16em"},
}


def check_font(font):
    """Reject characters that could break out of the style rule."""
    if any(ch in font for ch in "<>{};\\\n\r"):
        raise ValueError("bad font stack: %r" % (font,))
    return font


def _sizes(preset, unit):
    body, h3, h2, h1 = PRESETS[preset]

    def f(pt):
        v = pt if unit == "pt" else pt * 4 / 3
        return "%g%s" % (round(v, 2), unit)

    return (
        "  body { font-size: %s; }\n"
        "  h1 { font-size: %s; }\n"
        "  h2 { font-size: %s; }\n"
        "  h3, h4, h5, h6 { font-size: %s; }\n" % (f(body), f(h1), f(h2), f(h3))
    )


def build_css(preset, spacing, fg, bg, font=DEFAULT_FONT):
    """fg and bg are #RRGGBB strings."""
    sp = SPACING[spacing]
    extra = ""
    if "letter" in sp:
        extra = "  letter-spacing: %s;\n  word-spacing: %s;\n" % (sp["letter"], sp["word"])
    return (
        "body {\n"
        "  margin: 0;\n  padding: 1em;\n"
        "  background: %(bg)s;\n  color: %(fg)s;\n"
        "  font-family: %(font)s;\n"
        "  line-height: 1.5;\n"
        "  text-align: left;\n"
        "  hyphens: none;\n  -webkit-hyphens: none;\n"
        "  font-style: normal;\n"
        "%(extra)s"
        "}\n"
        "main { display: block; }\n"
        "p { margin: 0 0 %(para)s; }\n"
        "h1, h2, h3, h4, h5, h6 {\n"
        "  margin: 1.2em 0 0.5em;\n  font-weight: bold;\n"
        "  page-break-after: avoid;\n  break-after: avoid;\n}\n"
        "ul, ol { margin: 0 0 %(para)s; padding-left: 1.5em; }\n"
        "li { margin-bottom: 0.25em; }\n"
        "li::marker { font-size: 1em; }\n"
        "a, a:visited, a:hover, a:active { color: %(fg)s; text-decoration: underline; }\n"
        "strong { font-weight: bold; }\n"
        "em, i { font-style: normal; font-weight: bold; }\n"
        "blockquote {\n  margin: 0 0 %(para)s;\n  padding-left: 1em;\n"
        "  border-left: 0.25em solid %(fg)s;\n}\n"
        "hr { border: 0; border-top: 2px solid %(fg)s; margin: 1.5em 0; }\n"
        "pre, code { font-family: \"Courier New\", Courier, monospace; font-size: 1em; }\n"
        "pre {\n  white-space: pre-wrap;\n  padding: 0.5em;\n  border: 2px solid %(fg)s;\n"
        "  margin: 0 0 %(para)s;\n}\n"
        ".img { border: 2px solid %(fg)s; padding: 0.5em; }\n"
        "p.img { display: block; }\n"
        "@media screen {\n"
        "  main { max-width: 60ch; margin: 0 auto; }\n"
        "%(screen)s"
        "}\n"
        "@media print {\n"
        "  @page { margin: 0.75in; }\n"
        "%(print)s"
        "}\n"
    ) % {
        "fg": fg, "bg": bg, "font": check_font(font), "extra": extra, "para": sp["para"],
        "screen": _sizes(preset, "px"), "print": _sizes(preset, "pt"),
    }
