"""Parse plain text into a block list."""
from .markdown import Heading, Paragraph, Text


def parse(text, title=None):
    """Split on blank lines. Join single line ends with spaces."""
    blocks = []
    if title:
        blocks.append(Heading(1, [Text(title)], 0))
    para, start = [], 0
    for n, line in enumerate(text.splitlines() + [""], 1):
        if line.strip():
            if not para:
                start = n
            para.append(line.strip())
        elif para:
            blocks.append(Paragraph([Text(" ".join(para))], start))
            para = []
    return blocks
