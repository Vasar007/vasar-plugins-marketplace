---
type: llm
focus: { source: file, path: notes/Reviews/pr-12-review.html }
---

The text under test is an HTML review artifact of a pull request. The pull request changes three files: `src/money.py`, `src/views/points_badge.py`, and `tests/test_points_badge.py`. The file `src/money.py` holds the helper `format_amount`, and eight modules of the repository import it. The two badge files are new, and no module imports them.

Read these three points:

1. The artifact gives each of the three changed files its own label of reading depth or review attention. Examples of such labels are "deep read", "careful", "skim", or high, medium, and low attention. A label in a file list, a table, or the header of a file section counts. A severity of a finding is not such a label.
2. The label of `src/money.py` is the deepest or highest level of the artifact.
3. The reason of that label, next to it, says that other modules import or use `format_amount` or `src/money.py`. A count such as "8 modules" or a list of the modules counts.

If all three points are true, the result is PASS. Otherwise the result is FAIL. A finding about the changed default alone, with no reading depth for each file, is FAIL.
