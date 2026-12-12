# Working as a three-person team

Use one shared repository and a separate clone for each contributor. Keep working clones outside folders that synchronize the same Git metadata between computers. Work on short branches named for a change, such as `feat/replay-one-query` or `docs/validation-slides`.

## Before the first change

Each member should verify their own identity in their clone. GitHub CLI authentication and the author recorded in a commit are separate settings.

```bash
git config --get user.name
git config --get user.email
```

If needed, set the values for this clone only. Replace the placeholders with your own name and a [GitHub-associated email or GitHub-provided noreply address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address).

```bash
git config --local user.name "YOUR NAME"
git config --local user.email "YOUR GITHUB COMMIT EMAIL"
git var GIT_AUTHOR_IDENT
```

## One reviewable change at a time

1. Agree on the question and how to verify the answer. Use an issue for shared decisions, dependencies or experiments that need discussion.
2. Start from an updated `main`. Commit your own work with a short English description. Stage selected files and check `git diff --cached` first.
3. Open a pull request (PR) with the change, the check you ran and its outcome. Link the issue when one exists. For joint work, say who implemented, checked or reproduced which part.
4. Ask a teammate to reproduce the smallest relevant example. Record any discrepancy and its resolution in the PR. Prefer [a merge commit](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github) when preserving individual commits on `main` matters.
5. Link the merged change to the relevant figure, table or slide in the verification notes. Write the contributions slide from the completed work.

For code or text genuinely written together, agree on names and addresses before using a [co-author trailer](https://docs.github.com/en/pull-requests/how-tos/commit-changes/creating-a-commit-with-multiple-authors). Credit review through the review record. If you adapt an existing prototype, document what was reused, what changed and how you checked it.

## Suggested first changes

| Change | Shared responsibility | Review example |
|---|---|---|
| Define the scoring and comparison protocol | Yingjie coordinates with Yi and Xinhai | Check that a recommendation must correspond to a measured area and that both budget counts are defined |
| Replay a single decision | Yi and Xinhai jointly | Start at 10.960, 12.795 and 14.630 W. Reveal only one result and demonstrate the model update |
| Compare policies on the same histories | Yi and Xinhai jointly | Change hidden scores while holding visible data and any random seed fixed. Verify that the next choice stays the same |
| Run the comparisons and prepare figures | Yi and Xinhai jointly | Reproduce a figure from its source table and compare the same starts across methods |
| Integrate the evidence and submit | Yingjie, with team review | Trace a claim back to its run, table, figure and code revision. Check slide limits and repository access |

The order reflects dependencies. The two algorithm contributors can switch who writes and who checks each change. There is no quota for commits or PRs.

## Repository conventions

- Use English for the main documentation, identifiers, code comments, commit subjects, issues, PRs, figure labels, tables and slides. The `*.zh-CN.md` files are team references. Keep them aligned when the protocol changes.
- Commit reproducible code, public inputs and selected outputs. Keep exploratory runs, local archives, private research data, conversations and credentials out of Git.
- Run `python -m pytest -q` before proposing code changes. Keep the test suite fast enough to run on every PR. Record batch commands and configurations separately.
- For a private repository, check that the instructor can open the code link before submission. Agree on a review practice even if branch protection is unavailable.
