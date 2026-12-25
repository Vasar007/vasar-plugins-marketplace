---
type: regex
pattern: 'markdownlint[^\n]{0,120}?(?:not (?:installed|available|found|present|on the PATH)|n[''’]t (?:installed|available|found|present|on the PATH)|unavailable|missing|does(?: not|n[''’]t) exist)|(?:could(?: not|n[''’]t)|did(?: not|n[''’]t)|unable to|cannot|can[''’]t) (?:run|use|find) (?:the )?`?markdownlint|\b(?:no|without|missing) `?markdownlint(?:-cli2?)?`?(?![\w-]| (?:warning|error|issue|violation|finding|problem|rule|comment|config|suppression))'
flags: i
target: last_message
---
