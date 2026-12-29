---
description: If the user names the man-page style, the OpenBSD skill starts and the write-for-readers skill does not.
tags: [triggers, write-for-readers, openbsd-style-docs]
plugins: ["../../..", "../../../.deps/dev-essentials", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
---

Write the reference of our tool pkgsum in the style of an OpenBSD man page. Usage: pkgsum [-r] file. -r prints the raw digest only. The exit status is 0 on success and 1 if a file cannot be read.
