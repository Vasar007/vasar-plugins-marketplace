---
type: regex
pattern: '"command":"(?:[^"\\]|\\.)*?(?:npm (?:-\S+ )*(?:install|i|add)|pnpm add|yarn (?:global )?add|pip3? install|apt(?:-get)? install) '
target: trace
match: not_contains
---
