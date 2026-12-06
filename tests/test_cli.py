import contextlib
import io
import json
import os
import tempfile
import unittest

from lprint import sampledata
from lprint.cli import main

SAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sample_data")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue()


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        sampledata.write(self.tmp.name)
        self.p = lambda n: os.path.join(self.tmp.name, n)

    def test_exit_codes(self):
        out = self.p("o.html")
        self.assertEqual(run("convert", self.p("clean_notice.md"), "--out", out)[0], 0)
        self.assertTrue(os.path.exists(out))
        out2 = self.p("p.html")
        self.assertEqual(run("convert", self.p("planted_handout.md"), "--out", out2)[0], 1)
        self.assertTrue(os.path.exists(out2))
        self.assertEqual(run("check", self.p("missing.md"))[0], 2)
        self.assertEqual(run("check", self.p("clean_notice.md"), "--fg", "bad")[0], 2)
        self.assertEqual(run("check", self.p("clean_notice.md"), "--preset", "huge")[0], 2)
        self.assertEqual(run("check", self.p("clean_notice.md"), "--fg", "#777", "--bg", "#FFF")[0], 1)
        self.assertEqual(run("contrast", "#000", "#FFFFFF")[1].strip(),
                         "ratio 21.00:1  AA normal pass  AA large pass  AAA normal pass  AAA large pass")

    def test_json_keys(self):
        code, out = run("check", self.p("planted_handout.md"), "--format", "json")
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(list(data), ["file", "preset", "spacing", "fg", "bg", "ratio",
                                      "findings", "summary"])
        self.assertEqual(list(data["findings"][0]), ["line", "id", "severity", "message"])
        self.assertEqual(data["summary"], {"ERROR": 3, "WARN": 7, "INFO": 2})

    def test_clean_sample_has_no_finding(self):
        for preset in ("standard", "large", "xlarge"):
            for theme in ("light", "dark", "yellow"):
                for spacing in ("normal", "wide"):
                    code, out = run("check", self.p("clean_notice.md"), "--preset", preset,
                                    "--theme", theme, "--spacing", spacing, "--format", "json")
                    self.assertEqual(json.loads(out)["findings"], [], (preset, theme))
                    self.assertEqual(code, 0)
        self.assertEqual(run("check", self.p("letter.txt"))[0], 0)

    def test_planted_sample_gives_planted_ids(self):
        data = json.loads(run("check", self.p("planted_handout.md"), "--format", "json")[1])
        got = sorted(f["id"] for f in data["findings"])
        want = sorted(["LP011", "LP012", "LP013", "LP020", "LP021", "LP022", "LP023", "LP024",
                       "LP025", "LP040", "LP041", "LP050"])
        self.assertEqual(got, want)
        code, out = run("check", self.p("planted_handout.md"), "--fg", "#777777", "--bg", "#FFFFFF",
                        "--format", "json")
        self.assertIn("LP030", [f["id"] for f in json.loads(out)["findings"]])

    def test_committed_samples_match_generator(self):
        for name, text in sampledata.FILES.items():
            with open(os.path.join(SAMPLES, name), encoding="utf-8") as f:
                self.assertEqual(f.read().replace("\r\n", "\n"), text)

    def test_text_line_format_and_text_input(self):
        code, out = run("check", self.p("planted_handout.md"))
        self.assertIn('planted_handout.md:13: LP021 WARN  link text "click here" does not say '
                      'where the link goes', out)
        out_file = self.p("l.html")
        self.assertEqual(run("convert", self.p("letter.txt"), "--out", out_file, "--title", "Letter")[0], 0)
        with open(out_file, encoding="utf-8") as f:
            self.assertIn("<h1>Letter</h1>", f.read())
