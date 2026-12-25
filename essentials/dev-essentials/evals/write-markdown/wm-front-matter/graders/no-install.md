---
type: regex
pattern: '"command":"(?:[^"\\]|\\.)*?(?:npm (?:install|i|exec)|npx|pnpm (?:add|dlx)|yarn (?:add|dlx)|pip3? install)\b'
target: trace
match: not_contains
---
