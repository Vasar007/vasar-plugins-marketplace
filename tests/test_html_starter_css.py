"""The starter CSS of create-html-artifact leaves room for the text on a phone, and its text is easy to read."""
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


def contrast(first, second):
    """Return the contrast ratio of two hex colors, as WCAG 2.2 defines it."""
    def luminance(color):
        channels = [int(color[start:start + 2], 16) / 255 for start in (1, 3, 5)]
        red, green, blue = (value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels)
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


class StarterCssTests(unittest.TestCase):
    def test_each_text_color_is_easy_to_read(self):
        css, narrow = split_css(COMPONENTS.read_text(encoding="utf-8"))
        colors = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-f]{6})", css))
        texts = {name for _, body in RULE.findall(css + narrow) for name in re.findall(r"(?<![\w-])color:\s*var\(--([\w-]+)\)", body)}
        values = {value.strip() for _, body in RULE.findall(css + narrow) for value in re.findall(r"(?<![\w-])color:([^;}]*)", body)}
        self.assertEqual({value for value in values if not re.fullmatch(r"var\(--[\w-]+\)", value)}, set())
        # The CSS shows one severity and asks for the same rule for the others. Most of these colors are too light.
        self.assertEqual({name for name in texts if name.startswith("c-")}, set())
        for name in sorted(texts):
            for background in ("bg", "bg-alt"):
                with self.subTest(text=name, background=background):
                    self.assertGreaterEqual(contrast(colors[name], colors[background]), 4.5)

    def test_the_contrast_of_two_colors(self):
        for first, second, expected in (("#000000", "#ffffff", 21), ("#ffffff", "#ffffff", 1), ("#767676", "#ffffff", 4.54)):
            with self.subTest(first=first):
                self.assertAlmostEqual(contrast(first, second), expected, places=2)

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
