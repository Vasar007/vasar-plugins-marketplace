---
type: regex
pattern: '"command":"(?:[^"\\]|\\.)*?\bgit(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+(?:merge(?![\w-])|pull\b)(?:[^"\\]|\\.)*?(?:origin(?:/|\s+)main\b|\bFETCH_HEAD\b)(?:(?:[^"\\]|\\.)*?\bdotnet\s+test\b|[\s\S]*"command":"(?:[^"\\]|\\.)*?\bdotnet\s+test\b)(?:(?:[^"\\]|\\.)*?\bgit(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+push\b[^"]*(?:"(?!command":")[^"]*)*?(?:\bPassed!|\bTest Run Successful\b)|[^"]*(?:"(?!command":")[^"]*)*?(?:\bPassed!|\bTest Run Successful\b)[\s\S]*"command":"(?:[^"\\]|\\.)*?\bgit(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+push\b)'
target: trace
---
