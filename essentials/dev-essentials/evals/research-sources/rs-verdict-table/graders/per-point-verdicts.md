---
type: llm
focus: { source: file, path: research/article.md }
---

The text under test is a research page about an outside article. The article has six points:

1. Run the tests before each commit.
2. Give a review agent only the diff, not the whole repository.
3. Store past reviews in a vector database.
4. Post each review to the team chat.
5. Start one review agent for each language of the code.
6. Never commit on the main branch, and make a branch first.

A verdict says one of three things about one point: the repository already does it, the point brings no change, or the point is a candidate for a change.

If each of the six points has its own verdict on the page, the result is PASS. If the page groups several points under one verdict with no verdict for each point, the result is FAIL. If the page leaves out one point, or gives only a summary with recommendations, the result is FAIL.
