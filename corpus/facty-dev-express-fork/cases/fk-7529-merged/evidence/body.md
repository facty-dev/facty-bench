Two entries in the **Emeritus Triagers** list have each other's names attached.

- `lekanikotun` is listed as **Troy Goode** — that is the name of `troygoode`, who is correctly listed under *TC emeriti members* further up the same file.
- `marsonya` is listed as **Lekan Ikotun** — which is `lekanikotun`'s name, not theirs.

Both accounts already appear in the project, so I checked how each one is rendered elsewhere before changing anything:

- PR #4239 ("request to add Olalekan Ikotun to the triage team") added the `lekanikotun` entry as `[lekanikotun](https://github.com/lekanikotun) - **Lekan Ikotun**`, which is the name this PR restores.
- The GitHub profile display name for `marsonya` is *akhil marsonya*, which is what I used for that entry.

So this restores **Lekan Ikotun** to `lekanikotun` and gives `marsonya` their own profile name instead of someone else's. It also drops the duplicate *Troy Goode* that was sitting in the triager list.

If you'd rather `marsonya` be a bare handle — the list already does that for `krzysdz` and `niftylettuce` — that is a one-word change and I'm happy to adjust.

Documentation only, no code touched, so no tests are needed.
