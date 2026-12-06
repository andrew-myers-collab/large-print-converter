"""Findings for headings, links, images, text, and contrast."""
import re
from dataclasses import dataclass

from .color import contrast_ratio
from .markdown import (Code, CodeSpan, Em, Heading, Image, Link, ListBlock, Paragraph,
                       Quote, Strong, plain)

BAD_LINK_TEXT = {"click here", "here", "click", "more", "read more", "link",
                 "this link", "this", "learn more", "details"}
ALLOWED_SCHEMES = {"http", "https", "mailto", "tel"}
SEVERITIES = ("ERROR", "WARN", "INFO")


@dataclass
class Finding:
    line: int
    id: str
    severity: str
    message: str


def url_allowed(url):
    """Return True for http, https, mailto, tel, relative paths, and #anchors."""
    u = "".join(ch for ch in url if ord(ch) > 32 and ord(ch) != 127)
    if u.startswith("//"):
        return False
    m = re.match(r"^([^/?#]*):", u)
    return m.group(1).lower() in ALLOWED_SCHEMES if m else True


def _walk(nodes):
    for n in nodes:
        yield n
        if isinstance(n, (Strong, Em)):
            yield from _walk(n.children)


def _sources(blocks):
    """Yield (kind, inlines, line) for each block that holds inline text."""
    for b in blocks:
        if isinstance(b, Heading):
            yield "heading", b.inlines, b.line
        elif isinstance(b, Paragraph):
            yield "para", b.inlines, b.line
        elif isinstance(b, ListBlock):
            yield from _list_sources(b)
        elif isinstance(b, Quote):
            yield from _sources(b.blocks)


def _list_sources(lb):
    for it in lb.items:
        yield "item", it.inlines, it.line
        if it.sub:
            yield from _list_sources(it.sub)


def _headings(blocks):
    for b in blocks:
        if isinstance(b, Heading):
            yield b
        elif isinstance(b, Quote):
            yield from _headings(b.blocks)


def _norm(text):
    return text.strip().lower().rstrip(".,;:!?").strip()


def _all_caps(text):
    letters = [c for c in text if c.isalpha()]
    return len(text.split()) >= 3 and bool(letters) and all(c.isupper() for c in letters)


def check_headings(blocks, has_title):
    out = []
    heads = list(_headings(blocks))
    if not any(h.level == 1 for h in heads) and not has_title:
        out.append(Finding(0, "LP010", "WARN", "no H1 heading and no title"))
    h1s = [h for h in heads if h.level == 1]
    if len(h1s) > 1:
        out.append(Finding(h1s[1].line, "LP011", "WARN", "more than one H1 heading"))
    prev = None
    for h in heads:
        if prev is not None and h.level > prev + 1:
            out.append(Finding(h.line, "LP012", "WARN",
                               "heading level jumps from H%d to H%d" % (prev, h.level)))
        prev = h.level
        if not plain(h.inlines).strip():
            out.append(Finding(h.line, "LP013", "ERROR", "heading has no text"))
    last = None
    for b in blocks:
        if isinstance(b, Heading):
            key = (b.level, plain(b.inlines).strip().lower())
            if last == key and key[1]:
                out.append(Finding(b.line, "LP014", "WARN",
                                   'heading "%s" repeats the heading before it' % plain(b.inlines).strip()))
            last = key
        else:
            last = None
    return out


def check_links(blocks):
    out = []
    seen = {}
    reported = set()
    for _kind, inlines, line in _sources(blocks):
        for n in _walk(inlines):
            if isinstance(n, Image) and not n.alt.strip():
                out.append(Finding(line, "LP025", "WARN", "image has no alt text"))
            if not isinstance(n, Link):
                continue
            text = n.text.strip()
            if not text:
                out.append(Finding(line, "LP020", "ERROR", "link has no text"))
            else:
                norm = _norm(text)
                if norm in BAD_LINK_TEXT:
                    out.append(Finding(line, "LP021", "WARN",
                                       'link text "%s" does not say where the link goes' % text))
                if re.match(r"^https?://\S+$", text) and len(text) > 40:
                    out.append(Finding(line, "LP022", "WARN", "link text is a long bare URL"))
                if norm in seen and seen[norm] != n.url and norm not in reported:
                    reported.add(norm)
                    out.append(Finding(line, "LP023", "WARN",
                                       'link text "%s" points to different URLs' % text))
                seen.setdefault(norm, n.url)
            if not url_allowed(n.url):
                out.append(Finding(line, "LP024", "ERROR",
                                   "link URL scheme is not allowed; the link is shown as plain text"))
    return out


def check_text(blocks, markdown):
    out = []
    em_line = None
    for kind, inlines, line in _sources(blocks):
        if kind in ("heading", "para") and _all_caps(plain(inlines)):
            out.append(Finding(line, "LP040", "WARN", "text is all upper case and hard to read"))
        if markdown and em_line is None and any(isinstance(n, Em) for n in _walk(inlines)):
            em_line = line
    if em_line is not None:
        out.append(Finding(em_line, "LP041", "INFO",
                           "emphasis is shown as bold because italic is hard to read"))
    return out


def check_contrast(fg, bg):
    r = contrast_ratio(fg, bg)
    if r < 4.5:
        return [Finding(0, "LP030", "ERROR", "contrast ratio %.2f:1 is below 4.5:1" % r)]
    if r < 7:
        return [Finding(0, "LP031", "WARN", "contrast ratio %.2f:1 is below 7:1" % r)]
    return []


def check_document(blocks, fg, bg, markdown=True, has_title=False, html_line=None):
    """Return all findings, sorted by line then ID."""
    out = check_contrast(fg, bg) + check_text(blocks, markdown)
    if markdown:
        out += check_headings(blocks, has_title) + check_links(blocks)
        if html_line:
            out.append(Finding(html_line, "LP050", "INFO", "raw HTML in the input is shown as text"))
    return sorted(out, key=lambda f: (f.line, f.id))


def summary(findings):
    return {s: sum(1 for f in findings if f.severity == s) for s in SEVERITIES}
