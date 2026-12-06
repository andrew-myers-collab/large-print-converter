import unittest

from lprint.markdown import Heading, plain
from lprint.plaintext import parse


class PlainTextTests(unittest.TestCase):
    def test_paragraphs(self):
        self.assertEqual(len(parse("a\n\nb\n\n\nc")), 3)

    def test_line_joins(self):
        b = parse("one\ntwo\nthree\n")
        self.assertEqual(plain(b[0].inlines), "one two three")
        self.assertEqual(b[0].line, 1)

    def test_title_as_h1(self):
        b = parse("text", title="My Title")
        self.assertIsInstance(b[0], Heading)
        self.assertEqual((b[0].level, plain(b[0].inlines)), (1, "My Title"))
        self.assertFalse(any(isinstance(x, Heading) for x in parse("# not a heading")))
