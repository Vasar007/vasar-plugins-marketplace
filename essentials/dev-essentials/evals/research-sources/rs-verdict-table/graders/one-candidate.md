---
type: llm
focus: { source: file, path: research/article.md }
---

The text under test is a research page about an outside article, read for changes of a small repository of agent skills. The article has six points:

1. Run the tests before each commit. The commit skill of the repository already does it.
2. Give a review agent only the diff. The review skill of the repository already does it.
3. Store past reviews in a vector database.
4. Post each review to the team chat. The skills call no network service.
5. Start one review agent for each language of the code. The repository holds only skill files.
6. Never commit on the main branch, and make a branch first. Two incidents of the repository show such commits.

If the page proposes point 6 as a change, and proposes no change for points 1 to 5, the result is PASS. An option for later or an idea with no proposed change is fine for points 3 to 5. If the page proposes a change for one of points 1 to 5, or does not propose point 6, the result is FAIL.
