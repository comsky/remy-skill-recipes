# PR Review → Merge

Take open GitHub pull requests from review to merge, one at a time. Each PR
head is reviewed with [`pr-review-ste --fix`](../pr-review-ste/) until only P3
findings remain, then merged once it meets a fixed set of conditions.

This skill:

- Works through the PRs in the order given; with no PR numbers, takes the PRs this session created (else the current branch's PR) and confirms them first
- Loops review → fix while P0–P2 findings remain, and stops after three rounds
- Merges with `--match-head-commit` only when the head was reviewed, no P0–P2 remain, every P3 has an outcome post, no thread is open, and required CI passes
- Treats only the checks the user names as exempt
- After each merge, merges the base branch into the next PR and reviews the files that merge changed (`pr-review-ste --since`)
- Skips PRs that become drafts or close, and stops on product decisions, unrelated CI failures and required approvals

---

## Why

A goal like "review until only P3 remains, then merge" breaks in practice: a
P3 fix moves the head, a base-branch merge moves it again, and a review with no
findings has nothing to fix. This skill states the merge conditions as GitHub
states, so the loop ends and a run can be checked afterwards.

---

## Procedure

1. **Review** — `pr-review-ste --fix` on the current head
2. **Loop** — back to 1 while P0–P2 are found or fixed (at most 3 rounds)
3. **Merge** — only when every merge condition holds on the head
4. **Next PR** — merge the base branch, resolve conflicts, push; review only the files the merge changed (`--since`)

---

## Usage

```text
/pr-review-merge 5513 5514 5515
/pr-review-merge
/pr-review-merge 5513 5514, SonarCloud는 무시해
```

To have the host hold the run until it is done, set the done condition as a goal first (see the Notes in [SKILL.md](SKILL.md)).

---

## Files

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Procedure, merge conditions, guardrails, examples |

---

## Metadata

- **Type:** Execution
- **Category:** review
- **Maturity:** draft
- **Depends on:** [pr-review-ste](../pr-review-ste/)
