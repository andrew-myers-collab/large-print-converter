"""Synthetic sample documents for Acme Demo Community Center."""
import os

CLEAN = """\
# Acme Demo Community Center Notice

Our synthetic center opens at **9 a.m.** on weekdays. This notice is test data.

## Events This Month

- Coffee morning in the main hall
- Reading circle in room 2
  - Bring a book to share
  - Large print copies are on the shelf
- Walking group at the park gate

## How To Join

1. Visit the front desk.
2. Pick a program.
3. Fill in the form.

> Everyone is welcome. Ask a volunteer if you need help.

Read the [program schedule](https://example.com/schedule) or write to [the front desk](mailto:desk@example.com).

![Photo of the front desk](images/desk.png)
"""

PLANTED = (
    "# Acme Demo Community Center Handout\n"
    "\n"
    "This page is synthetic test data with planted problems.\n"
    "\n"
    "# Winter Programs\n"
    "\n"
    "## Classes\n"
    "\n"
    "#### Room Rules\n"
    "\n"
    "## \n"
    "\n"
    "To see the classes, [click here](https://example.com/classes).\n"
    "\n"
    "Send the form to [](https://example.com/empty) today.\n"
    "\n"
    "Sign up with [the sign-up page](javascript:signup) now.\n"
    "\n"
    "The [Schedule](https://example.com/schedule-a) is posted. "
    "The [Schedule](https://example.com/schedule-b) has changed.\n"
    "\n"
    "[https://example.com/community/winter/programs/schedule/list1]"
    "(https://example.com/community/winter/programs/schedule/list1)\n"
    "\n"
    "![](images/photo.png)\n"
    "\n"
    "THIS NOTICE IS VERY IMPORTANT.\n"
    "\n"
    "This line has *emphasized* text.\n"
    "\n"
    "A <b>bold</b> tag in the source.\n"
)

LETTER = """\
Dear neighbor,

The Acme Demo Community Center will hold a coffee morning on Friday. This letter is synthetic test data.
Please come and bring a friend.

We hope to see you there.
Acme Demo Community Center
"""

FILES = {"clean_notice.md": CLEAN, "planted_handout.md": PLANTED, "letter.txt": LETTER}


def write(out_dir):
    """Write the sample files. Return the list of paths."""
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for name, text in FILES.items():
        path = os.path.join(out_dir, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        paths.append(path)
    return paths
