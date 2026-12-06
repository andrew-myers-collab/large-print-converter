import unittest

from lprint.markdown import (Code, CodeSpan, Em, Heading, Image, Link, ListBlock, Paragraph,
                             Quote, Rule, Strong, Text, parse, parse_inlines, plain)


class MarkdownTests(unittest.TestCase):
    def test_headings_need_space(self):
        b = parse("# One\n###### Six\n#NoSpace\n")
        self.assertEqual([x.level for x in b if isinstance(x, Heading)], [1, 6])
        self.assertIsInstance(b[2], Paragraph)
        self.assertEqual(b[0].line, 1)

    def test_empty_heading(self):
        b = parse("## \n")
        self.assertEqual(plain(b[0].inlines), "")

    def test_paragraph_joins(self):
        b = parse("a\nb\n\nc\n")
        self.assertEqual(len(b), 2)
        self.assertEqual(plain(b[0].inlines), "a b")

    def test_bullets_and_numbers(self):
        b = parse("- a\n* b\n+ c\n")
        self.assertEqual(len(b), 1)
        self.assertFalse(b[0].ordered)
        self.assertEqual(len(b[0].items), 3)
        n = parse("1. a\n2) b\n")[0]
        self.assertTrue(n.ordered)
        self.assertEqual(len(n.items), 2)

    def test_nested_list(self):
        lb = parse("- a\n  - b\n  - c\n- d\n")[0]
        self.assertEqual(len(lb.items), 2)
        self.assertIsInstance(lb.items[0].sub, ListBlock)
        self.assertEqual(len(lb.items[0].sub.items), 2)

    def test_quote(self):
        q = parse("> hello\n> world\n")[0]
        self.assertIsInstance(q, Quote)
        self.assertEqual(plain(q.blocks[0].inlines), "hello world")

    def test_rule(self):
        self.assertTrue(all(isinstance(parse(s)[0], Rule) for s in ("---", "***", "___", "-----")))

    def test_fence(self):
        b = parse("```\n# not heading\n- not list\n```\n")
        self.assertIsInstance(b[0], Code)
        self.assertEqual(b[0].text, "# not heading\n- not list")

    def test_inline_strong_em_code(self):
        n = parse_inlines("**a** *b* _c_ `d`")
        kinds = [type(x) for x in n if not isinstance(x, Text)]
        self.assertEqual(kinds, [Strong, Em, Em, CodeSpan])
        self.assertEqual(len(parse_inlines("snake_case_name")), 1)

    def test_links_and_autolinks(self):
        n = parse_inlines("[a](http://x.test/p) <https://y.test> ![alt](i.png)")
        links = [x for x in n if isinstance(x, Link)]
        self.assertEqual([(x.text, x.url) for x in links],
                         [("a", "http://x.test/p"), ("https://y.test", "https://y.test")])
        self.assertEqual([x.alt for x in n if isinstance(x, Image)], ["alt"])

    def test_escapes(self):
        n = parse_inlines(r"\*not\* \_x\_ \[y\] \`z\` \\")
        self.assertEqual(len(n), 1)
        self.assertEqual(n[0].text, "*not* _x_ [y] `z` \\")
