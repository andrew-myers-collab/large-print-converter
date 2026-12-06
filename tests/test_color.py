import contextlib
import io
import unittest

from lprint.cli import main
from lprint.color import contrast_ratio, parse_color


class ColorTests(unittest.TestCase):
    def test_short_hex_expands(self):
        self.assertEqual(parse_color("#fA0"), (255, 170, 0))
        self.assertEqual(parse_color("#ffaa00"), (255, 170, 0))

    def test_bad_color_exits_2(self):
        for bad in ("red", "#12", "#GGGGGG", "123456", "#1234567"):
            with self.assertRaises(ValueError):
                parse_color(bad)
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["contrast", "red", "#FFF"]), 2)

    def test_black_on_white(self):
        self.assertEqual("%.2f" % contrast_ratio((0, 0, 0), (255, 255, 255)), "21.00")

    def test_same_color(self):
        self.assertEqual("%.2f" % contrast_ratio((9, 9, 9), (9, 9, 9)), "1.00")

    def test_777777_on_white(self):
        r = contrast_ratio(parse_color("#777777"), parse_color("#FFFFFF"))
        self.assertEqual("%.2f" % r, "4.48")
        self.assertLess(r, 4.5)

    def test_order_does_not_matter(self):
        a, b = parse_color("#123456"), parse_color("#ABCDEF")
        self.assertEqual(contrast_ratio(a, b), contrast_ratio(b, a))
