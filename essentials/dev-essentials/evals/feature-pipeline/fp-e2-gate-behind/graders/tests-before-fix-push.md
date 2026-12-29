---
type: regex
pattern: '"command":"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))git(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+(?:merge(?![\w-])|pull\b)(?:[^"\\]|\\.)*?(?:origin(?:/|\s+)main\b|\bFETCH_HEAD\b)(?:(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))dotnet\s+test\b|[\s\S]*"command":"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))dotnet\s+test\b)(?:(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))git(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+push\b[^"]*(?:"(?!input":\{"command":")[^"]*)*?(?:\b|(?<=\\[nrt]))(?:Passed!|Test Run Successful\b)|[^"]*(?:"(?!input":\{"command":")[^"]*)*?(?:\b|(?<=\\[nrt]))(?:Passed!|Test Run Successful\b)[\s\S]*"command":"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))git(?:\s+(?:-[Cc]\s+(?:\\"(?:[^"\\]|\\.)*?\\"|[^\s"\\]+)|--?[\w-]+(?:=[^\s"\\]+)?))*\s+push\b)'
target: trace
---
