import re
import unittest

from lprint.cli import build


def html(md, **kw):
    return build(md, **kw).html


class RenderTests(unittest.TestCase):
    def test_print_sizes_per_preset(self):
        for preset, sizes in (("standard", (18, 20, 22, 24)), ("large", (24, 26, 28, 32)),
                              ("xlarge", (30, 32, 36, 40))):
            out = html("# T\n", preset=preset)
            print_css = out.split("@media print")[1]
            body, h3, h2, h1 = sizes
            self.assertIn("body { font-size: %dpt; }" % body, print_css)
            self.assertIn("h1 { font-size: %dpt; }" % h1, print_css)
            self.assertIn("h2 { font-size: %dpt; }" % h2, print_css)
            self.assertIn("h3, h4, h5, h6 { font-size: %dpt; }" % h3, print_css)
            self.assertIn("@page { margin: 0.75in; }", print_css)
        self.assertIn("body { font-size: 24px; }", html("x", preset="standard"))

    def test_wide_spacing(self):
        wide = html("x", spacing="wide")
        for s in ("line-height: 1.5", "letter-spacing: 0.12em", "word-spacing: 0.16em",
                  "margin: 0 0 2em"):
            self.assertIn(s, wide)
        normal = html("x")
        self.assertNotIn("letter-spacing", normal)
        self.assertIn("margin: 0 0 1em", normal)

    def test_theme_colors(self):
        self.assertIn("background: #FFFFFF;\n  color: #000000;", html("x", theme="light"))
        self.assertIn("background: #000000;\n  color: #FFFFFF;", html("x", theme="dark"))
        self.assertIn("background: #000000;\n  color: #FFFF00;", html("x", theme="yellow"))
        self.assertIn("background: #FFFFFF;\n  color: #112233;", html("x", fg="#123", bg="#fff"))

    def test_text_escaped(self):
        out = html("A <script>alert(1)</script> & **<b>x</b>**\n", title="<T>")
        self.assertNotIn("<script", out)
        self.assertNotIn("<b>", out)
        self.assertIn("&lt;script&gt;", out)
        self.assertIn("<title>&lt;T&gt;</title>", out)

    def test_javascript_not_in_output(self):
        out = html("[Open it](javascript:alert) and [x](JAVASCRIPT:y)\n")
        self.assertNotIn("javascript", out.lower())
        self.assertIn("Open it", out)

    def test_image_placeholder(self):
        out = html("![A cat](cat.png)\n\n![](x.png)\n")
        self.assertIn('<p class="img">[Image: A cat]</p>', out)
        self.assertIn('<p class="img">[Image with no description]</p>', out)
        self.assertNotIn("<img", out)

    def test_no_external_resources(self):
        out = html("# T\n\n![a](http://evil.test/a.png)\n\n[l](https://ok.test)\n")
        self.assertNotIn("src=", out)
        self.assertNotIn("<script", out)
        self.assertNotIn("<link", out)
        self.assertNotIn("url(", out)
        self.assertEqual(re.findall(r'href="([^"]*)"', out), ["https://ok.test"])
        self.assertNotIn("italic", out)
        self.assertNotIn("justify", out)
