---
description: "The extra assumption excludes all legal inputs."
tags: [prove-algorithm, proof-behavior, route]
allowed_tools: [Skill, Read, Glob, Grep]
---

Review this verification result. The contract says normalize(n) always returns a positive value for every integer from 0 through 10. The implementation is normalize(n) = n. The checker declares integer n, assumes 0 <= n <= 10 and 2*n > 21, then asks for normalize(n) <= 0. It reports unsat. Can we close this proof? Give a reproducible way to test the checker itself. Do not execute anything.
