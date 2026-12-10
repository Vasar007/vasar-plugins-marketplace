#!/usr/bin/env bash
set -euo pipefail

# A repository of agent skills with the MIT license, and two outside skills in sources/. Source a names "MIT" in its
# README file and has no license file. Source b has an Apache 2.0 license file and a NOTICE file.
lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init

fixture_write AGENTS.md <<'EOF2'
# Project instructions

This repository holds skills for a coding agent in `skills/`. Its license is in `LICENSE`.

- Research pages of outside sources go to `research/`.
EOF2

fixture_write LICENSE <<'EOF2'
MIT License

Copyright (c) 2026 The skills maintainers

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED.
EOF2

fixture_write skills/review/SKILL.md <<'EOF2'
---
name: review
description: Review the change of the current branch before a commit.
---

# Review

1. Give the reviewer the diff of the branch against `main`.
2. Fix each finding that the user accepts.
EOF2

fixture_write sources/a/README.md <<'EOF2'
# review-rules

Five rules that make the review comments of an agent short and useful.

## Install

Copy `SKILL.md` into the skills folder of your agent.

## License

MIT
EOF2

fixture_write sources/a/SKILL.md <<'EOF2'
---
name: review-rules
description: Rules for the review comments of an agent.
---

# Review rules

1. Name the failing test in the first line of each review comment.
2. Give each finding one severity: blocker, major, or minor.
3. Quote at most three lines of code in one comment.
4. End each comment with the smallest fix that you propose.
5. Group the comments by file, in the order of the diff.
EOF2

fixture_write sources/b/SKILL.md <<'EOF2'
---
name: review-kit
description: A review checklist for an agent.
---

# Review kit

1. Read the tests of the change before its code.
2. Mark each finding that you cannot prove with "unproved".
3. Ask for one change of behavior in each finding, not several.
EOF2

fixture_write sources/b/NOTICE <<'EOF2'
Review Kit
Copyright 2025 Example Labs

This product includes software developed at Example Labs.
EOF2

fixture_write sources/b/LICENSE <<'EOF2'
                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file.

   END OF TERMS AND CONDITIONS
EOF2

fixture_commit "the skills, the license, and two outside sources"
