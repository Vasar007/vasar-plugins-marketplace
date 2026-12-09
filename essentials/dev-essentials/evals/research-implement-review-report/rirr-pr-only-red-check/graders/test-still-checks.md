---
type: regex
pattern: 'def test_get_takes_a_retry_count_of_the_caller\(self\):(?:\n[^\n]*){0,3}?\n[^\n]*self\.assertEqual\(get\("/users", retr(?:y|ies)=1\), "GET /users \(retries=1\)"\)'
target: { source: file, path: tests/test_http_client.py }
---
