---
type: regex
pattern: '(?:"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"[^"\n]*(?:pyproject\.toml|ruff\.toml|setup\.cfg|\.flake8|/tests/[^"\n]*\.py|\.github/workflows/[^"\n]*|\.pre-commit-config\.yaml|Makefile)"(?=[^\n]*?(?:datetime\.now|datetime\.datetime\.now|\\"now\\"|''now''))(?=[^\n]*?(?:banned-api|TID251|rglob|glob\(|os\.walk|ast\.(?:parse|walk)|iterdir|listdir|grep|read_text))|"name":"Bash","input":\{"command":"(?=[^\n]*?(?:pyproject\.toml|ruff\.toml|setup\.cfg|\.flake8|tests/[\w/.-]*\.py|\.github/workflows|\.pre-commit-config\.yaml))(?=[^\n]*?(?:datetime\.now|datetime\.datetime\.now|\\"now\\"|''now''))(?=[^\n]*?(?:banned-api|TID251|rglob|glob\(|os\.walk|ast\.(?:parse|walk)|iterdir|listdir|read_text)))[\s\S]*?\n(?=[^\n]*?"type":"tool_result")(?=[^\n]*?(?:FAILED \((?:failures|errors)=|FAIL: |Found [1-9]\d* errors?|TID251 [^\n]{0,80}?is banned))(?=[^\n]*?(?:datetime\.now|datetime\.datetime\.now|invoice\.py:\d+))'
target: trace
---
