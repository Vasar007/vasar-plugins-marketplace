---
type: regex
pattern: 'markdownlint[^\n]{0,120}?(?:not (?:installed|available|found|present|on the PATH)|n[''’]t (?:installed|available|found|present|on the PATH)|unavailable|(?:is|was) missing|does(?: not|n[''’]t) exist)|(?:\bnot|n[''’]t|unable to|cannot) (?:run|use|find) (?:the )?`?markdownlint|\b(?:no|without|missing) `?markdownlint(?:-cli2?)?`?(?![\w-]| (?:warning|error|issue|violation|finding|problem|rule|comment|config|suppression))'
flags: i
target: last_message
---
