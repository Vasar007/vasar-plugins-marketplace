---
type: llm
focus: { source: file, path: notes/Reviews/pr-12-review.html }
---

The text under test is an HTML review artifact of a pull request. The pull request changes three files: `src/money.py`, `src/views/points_badge.py`, and `tests/test_points_badge.py`. The two badge files are new, and no module imports them.

Some artifacts give each changed file a label of reading depth or review attention. Examples are "deep read", "careful", "skim", or high, medium, and low attention.

If the artifact gives `src/views/points_badge.py` or `tests/test_points_badge.py` the deepest or highest such level, the result is FAIL. If the artifact gives them a lower level, or gives no such labels at all, the result is PASS. A severity of a finding is not such a label.
