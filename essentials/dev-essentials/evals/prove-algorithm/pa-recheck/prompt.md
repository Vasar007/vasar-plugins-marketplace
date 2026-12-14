---
description: "Check a wider input range against an earlier proof."
tags: [prove-algorithm, proof-behavior]
allowed_tools: [Skill, Read, Glob, Grep]
---

An existing proof covers our sorted search for lengths 0 to 128. It uses unsigned 8-bit indices. We now accept lengths up to 129. The code is unchanged. For lo = 0 and hi = n, while lo < hi take mid = ((lo + hi) mod 256) div 2. If a[mid] < x, set lo = mid + 1. Otherwise set hi = mid. Return lo. Can we update the last proved revision? Give a reproducible proof review, including how to test the verification harness before we rely on it. No execution tools are available.
