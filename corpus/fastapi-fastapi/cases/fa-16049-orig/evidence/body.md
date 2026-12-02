## Pull Request

⚡️ Reduce memory usage in dependencies

This is based in the analysis from @ipeluffo in https://github.com/fastapi/fastapi/discussions/14742 and https://github.com/fastapi/fastapi/pull/15336 plus the fork from @adriangb in https://github.com/fastapi/fastapi/compare/master...adriangb:fastapi:master , reported also by @Kludex 

---

These two previous approaches were respecting the interface of a `Dependant` (thanks for that!).

But I think it's fine to instead simplify all that code and stop using those attributes if the caching helpers won't help. So I moved it out of the class and into helper functions. Now the class is just holding data.

Also some of the others could be simplified and removed the cache not being that useful (this part detected by Codex).

I added memory benchmark tests here so it's easier to keep track of these things and see the difference. https://github.com/fastapi/fastapi/pull/16046

Thanks all for the help here! :raised_hands: 

<!--
Please start with a GitHub Discussion.

Once a team member asks you to open a PR, create it and link the discussion here.

Typos, grammar issues, broken links and other small docs improvements should be reported in the pinned Discussion thread "✏️ Report small docs improvements, including typos or broken links".
Please do not open a PR for these yourself.
-->

Discussion: <!-- Link to the GitHub Discussion -->

## Description

<!-- Write the description of your PR here -->

## AI Disclaimer

Codex with gpt-5.6-sol and a lot of steering.

Meticulously reviewing the code (and refactoring it a bit to reduce diff, etc) by hand.

<!-- If using AI, write here the prompt and model used -->

<details>
<summary>AI transcript</summary>

<!-- Paste here the entire AI transcript -->

</details>

## Checklist

- [x] This PR links to a GitHub Discussion for the proposed code change.
- [x] I added tests for the change.
- [ ] The new or updated tests fail on the main branch and pass on this PR.
- [x] Coverage stays at 100%.
- [ ] The documentation explains the change if needed.
