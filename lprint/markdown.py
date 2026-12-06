"""Parse a documented Markdown subset into a block list."""
import re
from dataclasses import dataclass, field
from typing import List, Optional


# Inline nodes
@dataclass
class Text:
    text: str


@dataclass
class Strong:
    children: list


@dataclass
class Em:
    children: list


@dataclass
class CodeSpan:
    text: str


@dataclass
class Link:
    text: str
    url: str


@dataclass
class Image:
    alt: str
    src: str


# Block nodes
@dataclass
class Heading:
    level: int
    inlines: list
    line: int


@dataclass
class Paragraph:
    inlines: list
    line: int


@dataclass
class ListItem:
    inlines: list
    sub: Optional["ListBlock"]
    line: int


@dataclass
class ListBlock:
    ordered: bool
    items: List[ListItem] = field(default_factory=list)


@dataclass
class Quote:
    blocks: list


@dataclass
class Rule:
    pass


@dataclass
class Code:
    text: str


ESCAPABLE = "*_[]`\\"
AUTOLINK = re.compile(r"<(https?://[^\s<>]+)>")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
RULE = re.compile(r"^ {0,3}(?:-{3,}|\*{3,}|_{3,})[ \t]*$")
QUOTE = re.compile(r"^ {0,3}> ?")
LIST = re.compile(r"^([ \t]*)([-*+]|\d{1,9}[.)])[ \t]+(\S.*)$")
RAW_HTML = re.compile(r"<[A-Za-z/!][^>]*>")


def plain(inlines, images=False):
    """Return the plain text of inline nodes."""
    out = []
    for n in inlines:
        if isinstance(n, (Text, CodeSpan)):
            out.append(n.text)
        elif isinstance(n, (Strong, Em)):
            out.append(plain(n.children, images))
        elif isinstance(n, Link):
            out.append(n.text)
        elif isinstance(n, Image) and images:
            out.append(n.alt)
    return "".join(out)


def _link_at(s, i):
    """Match [text](url) at s[i] == '['. Return (text, url, end) or None."""
    j = i + 1
    while j < len(s) and s[j] != "]":
        j += 2 if s[j] == "\\" else 1
    if j >= len(s) or not s.startswith("(", j + 1):
        return None
    k = s.find(")", j + 2)
    if k < 0:
        return None
    return s[i + 1:j], s[j + 2:k].strip(), k + 1


def _close_em(s, i, mark):
    """Return the index of the closing em mark, or None."""
    if i + 1 >= len(s) or s[i + 1].isspace():
        return None
    k = i + 1
    while k < len(s):
        if s[k] == "\\":
            k += 2
            continue
        if s[k] == mark and not s[k - 1].isspace() and k > i + 1:
            nxt = s[k + 1] if k + 1 < len(s) else ""
            if mark == "*" and nxt == "*":
                k += 2
                continue
            if mark == "_" and nxt.isalnum():
                k += 1
                continue
            return k
        k += 1
    return None


def parse_inlines(s):
    out, buf = [], []

    def flush():
        if buf:
            out.append(Text("".join(buf)))
            buf.clear()

    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\" and i + 1 < n and s[i + 1] in ESCAPABLE:
            buf.append(s[i + 1])
            i += 2
            continue
        if c == "`":
            j = s.find("`", i + 1)
            if j > i + 1:
                flush()
                out.append(CodeSpan(s[i + 1:j]))
                i = j + 1
                continue
        if c == "!" and s.startswith("![", i):
            m = _link_at(s, i + 1)
            if m:
                flush()
                out.append(Image(plain(parse_inlines(m[0])), m[1]))
                i = m[2]
                continue
        if c == "[":
            m = _link_at(s, i)
            if m:
                flush()
                out.append(Link(plain(parse_inlines(m[0])).strip(), m[1]))
                i = m[2]
                continue
        if c == "<":
            m = AUTOLINK.match(s, i)
            if m:
                flush()
                out.append(Link(m.group(1), m.group(1)))
                i = m.end()
                continue
        if s.startswith("**", i):
            j = s.find("**", i + 2)
            if j > i + 2:
                flush()
                out.append(Strong(parse_inlines(s[i + 2:j])))
                i = j + 2
                continue
        if c == "*" or (c == "_" and (i == 0 or not s[i - 1].isalnum())):
            j = _close_em(s, i, c)
            if j:
                flush()
                out.append(Em(parse_inlines(s[i + 1:j])))
                i = j + 1
                continue
        buf.append(c)
        i += 1
    flush()
    return out


def _starts_block(line):
    return bool(line.lstrip().startswith("```") or HEADING.match(line)
                or RULE.match(line) or QUOTE.match(line) and line.lstrip().startswith(">")
                or LIST.match(line))


def _parse_list(lines, i, base):
    """Parse one list. Return (ListBlock, next index)."""
    raw = []  # each entry: [text, line, sub_ordered, sub_entries]
    ordered = None
    while i < len(lines):
        m = LIST.match(lines[i])
        if m:
            indent = len(m.group(1).expandtabs(4))
            is_num = m.group(2)[0].isdigit()
            entry = [m.group(3), base + i, None, []]
            if indent >= 2 and raw:
                if raw[-1][2] is None:
                    raw[-1][2] = is_num
                raw[-1][3].append(entry)
            else:
                if ordered is None:
                    ordered = is_num
                elif is_num != ordered:
                    break
                raw.append(entry)
            i += 1
        elif raw and lines[i].strip() and lines[i][:2] == "  ":
            target = raw[-1][3][-1] if raw[-1][3] else raw[-1]
            target[0] += " " + lines[i].strip()
            i += 1
        else:
            break

    def item(e):
        sub = None
        if e[3]:
            sub = ListBlock(e[2], [ListItem(parse_inlines(x[0]), None, x[1]) for x in e[3]])
        return ListItem(parse_inlines(e[0]), sub, e[1])

    return ListBlock(bool(ordered), [item(e) for e in raw]), i


def _parse_lines(lines, base):
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.lstrip().startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            blocks.append(Code("\n".join(lines[i + 1:j])))
            i = j + 1
            continue
        m = HEADING.match(line)
        if m:
            blocks.append(Heading(len(m.group(1)), parse_inlines(m.group(2) or ""), base + i))
            i += 1
            continue
        if RULE.match(line):
            blocks.append(Rule())
            i += 1
            continue
        if line.lstrip().startswith(">") and QUOTE.match(line):
            j = i
            inner = []
            while j < len(lines) and lines[j].lstrip().startswith(">") and QUOTE.match(lines[j]):
                inner.append(QUOTE.sub("", lines[j], count=1))
                j += 1
            blocks.append(Quote(_parse_lines(inner, base + i)))
            i = j
            continue
        if LIST.match(line):
            lb, i = _parse_list(lines, i, base)
            blocks.append(lb)
            continue
        j = i
        parts = []
        while j < len(lines) and lines[j].strip() and (j == i or not _starts_block(lines[j])):
            parts.append(lines[j].strip())
            j += 1
        blocks.append(Paragraph(parse_inlines(" ".join(parts)), base + i))
        i = j
    return blocks


def parse(text):
    """Parse Markdown text into a list of blocks."""
    return _parse_lines(text.splitlines(), 1)


def raw_html_line(text):
    """Return the first line number that holds raw HTML, or None."""
    fenced = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        s = re.sub(r"`[^`]*`", "", line)
        s = AUTOLINK.sub("", s)
        if RAW_HTML.search(s):
            return n
    return None
