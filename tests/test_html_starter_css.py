"""The starter CSS of create-html-artifact has a rule for narrow screens for each grid with a fixed column."""
import re
import unittest
from pathlib import Path

COMPONENTS = (Path(__file__).resolve().parent.parent / "essentials" / "dev-essentials" / "skills"
              / "create-html-artifact" / "references" / "css-components.md")
RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
# Two columns side by side, one of them at least 10em or 100px wide, leave no room for the other one on a phone.
WIDE_TRACK = re.compile(r"(?<![\w.(])(?:[1-9]\d{2,}px|[1-9]\d+r?em)\b")


def wide_grids(css):
    """Return the selectors whose grid has a wide fixed column next to another column."""
    found = set()
    for selector, body in RULE.findall(css):
        columns = re.search(r"grid-template-columns:([^;]*)", body)
        if columns and len(columns.group(1).split()) > 1 and WIDE_TRACK.search(columns.group(1)):
            found.add(selector.strip())
    return found


class StarterCssTests(unittest.TestCase):
    def setUp(self):
        css = "\n".join(re.findall(r"```css\n(.*?)```", COMPONENTS.read_text(encoding="utf-8"), re.S))
        self.wide, separator, narrow = css.partition("@media (max-width:")
        self.narrow = narrow.partition("{")[2] if separator else ""

    def test_each_wide_grid_has_a_rule_for_narrow_screens(self):
        grids = wide_grids(self.wide)
        self.assertIn(".file .row", grids)
        repaired = {selector.strip() for selector, body in RULE.findall(self.narrow) if "grid-template-columns:" in body}
        self.assertEqual(grids - repaired, set())
        self.assertEqual(wide_grids(self.narrow), set())


if __name__ == "__main__":
    unittest.main()
