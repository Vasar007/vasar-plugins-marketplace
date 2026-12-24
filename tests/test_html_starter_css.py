"""The starter CSS of create-html-artifact leaves room for the text on a phone."""
import re
import unittest
from pathlib import Path

COMPONENTS = (Path(__file__).resolve().parent.parent / "essentials" / "dev-essentials" / "skills"
              / "create-html-artifact" / "references" / "css-components.md")
RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
PIXELS = {"px": 1, "em": 16, "rem": 16}
# A phone is about 390 px wide. Fixed columns of more than this width leave too little room for the text beside them.
LIMIT = 240


def fixed_width(columns):
    """Return the sum of the fixed columns in px. A column of minmax() counts with its minimum."""
    columns = re.sub(r"minmax\(\s*([^,()]+),[^()]*\)", r"\1", columns)
    columns = re.sub(r"repeat\(\s*(\d+)\s*,([^()]*)\)", lambda found: f"{found.group(2)} " * int(found.group(1)), columns)
    columns = re.sub(r"repeat\([^()]*\)", "", columns)  # auto-fit and auto-fill wrap on a phone
    return sum(float(number) * PIXELS[unit] for number, unit in re.findall(r"(\d*\.?\d+)(px|r?em)\b", columns))


def wide_grids(css):
    """Return the selectors whose fixed columns are too wide for a phone."""
    found = set()
    for selectors, body in RULE.findall(css):
        columns = re.search(r"grid-template-columns:([^;]*)", body)
        if columns and fixed_width(columns.group(1)) > LIMIT:
            found.update(selector.strip() for selector in selectors.split(","))
    return found


def split_css(text):
    """Return the CSS for each screen, and the CSS in the media block for a narrow screen."""
    css = re.sub(r"/\*.*?\*/", "", "\n".join(re.findall(r"```css\n(.*?)```", text, re.S)), flags=re.S)
    narrow = "".join(re.findall(r"@media [^{]*(?:max-width:|width\s*<=?)\s*[4-9]\d\dpx[^{]*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", css))
    return re.sub(r"@media [^{]*\{(?:[^{}]*\{[^{}]*\})*\s*\}", "", css), narrow


class StarterCssTests(unittest.TestCase):
    def test_each_wide_grid_has_a_rule_for_narrow_screens(self):
        css, narrow = split_css(COMPONENTS.read_text(encoding="utf-8"))
        grids = wide_grids(css)
        self.assertIn(".file .row", grids)
        repaired = {selector.strip() for selectors, body in RULE.findall(narrow) if "grid-template-columns:" in body
                    for selector in selectors.split(",")}
        self.assertEqual(grids - repaired, set())
        self.assertEqual(wide_grids(narrow), set())

    def test_the_width_of_fixed_columns(self):
        for columns, expected in (("3em 1fr 22em", 400), ("160px 1fr", 160), ("repeat(3,240px)", 720),
                                  ("minmax(300px,1fr) 1fr", 300), ("12.5em 1fr", 200), ("3em minmax(0,1fr)", 48),
                                  ("repeat(auto-fit, minmax(140px,1fr))", 0)):
            with self.subTest(columns=columns):
                self.assertEqual(fixed_width(columns), expected)


if __name__ == "__main__":
    unittest.main()
