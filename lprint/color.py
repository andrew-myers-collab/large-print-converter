"""Color parsing and the WCAG 2.2 contrast ratio."""
import re

_HEX = re.compile(r"^#([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")


def parse_color(text):
    """Return (r, g, b) from #RGB or #RRGGBB. Raise ValueError otherwise."""
    m = _HEX.match(text.strip()) if isinstance(text, str) else None
    if not m:
        raise ValueError("bad color value: %r (use #RGB or #RRGGBB)" % (text,))
    h = m.group(1)
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb):
    return "#%02X%02X%02X" % rgb


def _lin(v):
    c = v / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (_lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a, b):
    """Return the unrounded ratio. The order of the colors does not matter."""
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def levels(ratio):
    """Return the WCAG pass flags. Compare the unrounded ratio."""
    return {
        "AA normal": ratio >= 4.5,
        "AA large": ratio >= 3,
        "AAA normal": ratio >= 7,
        "AAA large": ratio >= 4.5,
    }


def describe(ratio):
    parts = ["ratio %.2f:1" % ratio]
    for name, ok in levels(ratio).items():
        parts.append("%s %s" % (name, "pass" if ok else "fail"))
    return "  ".join(parts)
