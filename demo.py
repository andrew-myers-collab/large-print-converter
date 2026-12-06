"""Write the samples and HTML files to demo_out/ and print a summary."""
import os

from lprint import checks, color, sampledata
from lprint.cli import build, format_summary

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_out")


def run(name, preset, theme, show_ratio):
    with open(os.path.join(OUT, name), encoding="utf-8") as f:
        res = build(f.read(), "md", preset=preset, theme=theme)
    stem = name.rsplit(".", 1)[0]
    with open(os.path.join(OUT, "%s.%s.html" % (stem, preset)), "w", encoding="utf-8",
              newline="\n") as f:
        f.write(res.html)
    ratio = "ratio %.2f:1  " % res.ratio if show_ratio else ""
    print("%-21s%-9s%-6s  %sfindings: %s" % (name, preset, theme, ratio,
                                             format_summary(res.findings)))


def main():
    sampledata.write(OUT)
    run("clean_notice.md", "standard", "light", True)
    run("clean_notice.md", "xlarge", "yellow", True)
    run("planted_handout.md", "standard", "light", False)
    fg, bg = color.parse_color("#777777"), color.parse_color("#FFFFFF")
    f = checks.check_contrast(fg, bg)[0]
    print("contrast #777777 on #FFFFFF: %.2f:1  %s %s below 4.5:1"
          % (color.contrast_ratio(fg, bg), f.id, f.severity))
    print("Open demo_out/clean_notice.standard.html in a browser and print it.")


if __name__ == "__main__":
    main()
