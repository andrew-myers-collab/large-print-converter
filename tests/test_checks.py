import unittest

from lprint.checks import check_document
from lprint.markdown import parse, raw_html_line
from lprint.plaintext import parse as parse_text

BLACK, WHITE = (0, 0, 0), (255, 255, 255)


def run(md, **kw):
    return check_document(parse(md), BLACK, WHITE, html_line=raw_html_line(md), **kw)


def ids(md, **kw):
    return [f.id for f in run(md, **kw)]


class ChecksTests(unittest.TestCase):
    def test_lp010(self):
        self.assertIn("LP010", ids("text\n"))
        self.assertNotIn("LP010", ids("text\n", has_title=True))
        self.assertNotIn("LP010", ids("# T\n"))

    def test_lp011(self):
        self.assertEqual(ids("# A\n\n# B\n").count("LP011"), 1)

    def test_lp012(self):
        self.assertEqual(ids("# A\n\n## B\n\n#### C\n").count("LP012"), 1)
        self.assertNotIn("LP012", ids("# A\n\n## B\n\n### C\n\n## D\n"))

    def test_lp013(self):
        f = [x for x in run("# A\n\n## \n") if x.id == "LP013"]
        self.assertEqual((len(f), f[0].severity, f[0].line), (1, "ERROR", 3))

    def test_lp014(self):
        self.assertIn("LP014", ids("# A\n\n## Same\n## Same\n"))
        self.assertNotIn("LP014", ids("# A\n\n## Same\n\ntext\n\n## Same\n"))

    def test_lp020(self):
        f = [x for x in run("# A\n\n[](http://a.test)\n") if x.id == "LP020"]
        self.assertEqual(f[0].severity, "ERROR")

    def test_lp021(self):
        for t in ("click here", "Here.", "Read More", "learn more!"):
            self.assertIn("LP021", ids("# A\n\n[%s](http://a.test)\n" % t))
        self.assertNotIn("LP021", ids("# A\n\n[the schedule](http://a.test)\n"))

    def test_lp022(self):
        long_url = "https://example.com/" + "a" * 30
        self.assertIn("LP022", ids("# A\n\n[%s](%s)\n" % (long_url, long_url)))
        self.assertNotIn("LP022", ids("# A\n\n[https://a.test](https://a.test)\n"))

    def test_lp023(self):
        self.assertEqual(ids("# A\n\n[Go](http://a.test/1) [Go](http://a.test/2)\n").count("LP023"), 1)
        self.assertNotIn("LP023", ids("# A\n\n[Go](http://a.test/1) [Go](http://a.test/1)\n"))

    def test_lp024(self):
        for u in ("javascript:alert", "JaVa\tScript:x", "data:text/html,x", "//evil.test"):
            self.assertIn("LP024", ids("# A\n\n[x y](%s)\n" % u), u)
        for u in ("https://a.test", "mailto:a@b.test", "tel:555", "page.html", "#top", "/p?a=b:c"):
            self.assertNotIn("LP024", ids("# A\n\n[x y](%s)\n" % u), u)

    def test_lp025(self):
        self.assertIn("LP025", ids("# A\n\n![](a.png)\n"))
        self.assertNotIn("LP025", ids("# A\n\n![photo](a.png)\n"))

    def test_lp040(self):
        self.assertIn("LP040", ids("# A\n\nTHIS IS LOUD\n"))
        self.assertNotIn("LP040", ids("# A\n\nHELLO THERE\n"))
        self.assertIn("LP040", [f.id for f in check_document(parse_text("ALL CAPS TEXT HERE"),
                                                           BLACK, WHITE, markdown=False)])

    def test_lp041_once(self):
        self.assertEqual(ids("# A\n\n*one* and _two_\n\n*three*\n").count("LP041"), 1)
