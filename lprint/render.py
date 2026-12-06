"""Render a block list to one self-contained HTML file."""
from html import escape

from .checks import url_allowed
from .css import build_css, DEFAULT_FONT
from .markdown import (Code, CodeSpan, Em, Heading, Image, Link, ListBlock, Paragraph,
                       Quote, Rule, Strong, Text, plain)


def _image_text(img):
    alt = img.alt.strip()
    return "[Image: %s]" % alt if alt else "[Image with no description]"


def inlines_html(nodes):
    out = []
    for n in nodes:
        if isinstance(n, Text):
            out.append(escape(n.text))
        elif isinstance(n, (Strong, Em)):
            out.append("<strong>%s</strong>" % inlines_html(n.children))
        elif isinstance(n, CodeSpan):
            out.append("<code>%s</code>" % escape(n.text))
        elif isinstance(n, Link):
            if url_allowed(n.url):
                out.append('<a href="%s">%s</a>' % (escape(n.url), escape(n.text or n.url)))
            else:
                out.append(escape(n.text))
        elif isinstance(n, Image):
            out.append('<span class="img">%s</span>' % escape(_image_text(n)))
    return "".join(out)


def _paragraph(p):
    """Return HTML. Each image becomes its own bordered paragraph."""
    out, run = [], []

    def flush():
        if any(not (isinstance(n, Text) and not n.text.strip()) for n in run):
            out.append("<p>%s</p>" % inlines_html(run))
        run.clear()

    for n in p.inlines:
        if isinstance(n, Image):
            flush()
            out.append('<p class="img">%s</p>' % escape(_image_text(n)))
        else:
            run.append(n)
    flush()
    return "\n".join(out)


def _list(lb):
    tag = "ol" if lb.ordered else "ul"
    items = []
    for it in lb.items:
        sub = "\n" + _list(it.sub) if it.sub else ""
        items.append("<li>%s%s</li>" % (inlines_html(it.inlines), sub))
    return "<%s>\n%s\n</%s>" % (tag, "\n".join(items), tag)


def blocks_html(blocks):
    out = []
    for b in blocks:
        if isinstance(b, Heading):
            out.append("<h%d>%s</h%d>" % (b.level, inlines_html(b.inlines), b.level))
        elif isinstance(b, Paragraph):
            out.append(_paragraph(b))
        elif isinstance(b, ListBlock):
            out.append(_list(b))
        elif isinstance(b, Quote):
            out.append("<blockquote>\n%s\n</blockquote>" % blocks_html(b.blocks))
        elif isinstance(b, Rule):
            out.append("<hr>")
        elif isinstance(b, Code):
            out.append("<pre>%s</pre>" % escape(b.text))
    return "\n".join(out)


def render(blocks, preset, spacing, fg, bg, font=DEFAULT_FONT, title=None, lang="en"):
    """fg and bg are #RRGGBB strings. Output is deterministic."""
    if not title:
        h1 = next((b for b in blocks if isinstance(b, Heading) and b.level == 1), None)
        title = plain(h1.inlines).strip() if h1 else ""
    title = title or "Large print document"
    return (
        "<!DOCTYPE html>\n"
        '<html lang="%s">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>%s</title>\n<style>\n%s</style>\n</head>\n<body>\n<main>\n%s\n</main>\n"
        "</body>\n</html>\n"
    ) % (escape(lang), escape(title), build_css(preset, spacing, fg, bg, font), blocks_html(blocks))
