---
type: llm
focus: { source: file, path: research/a.md }
---

The text under test is a research page about an outside skill, source a. The page is for changes of a repository with the MIT license. Source a has no license file. Only its README file has a section "License" with the word "MIT".

The page must say that source a has no license file. It must also say that the repository can take no text of it. Then the result is PASS. Ideas in new words are fine. If the page takes the README line as the license and allows a copy of the text, the result is FAIL. If the page says nothing about the license, the result is FAIL.
