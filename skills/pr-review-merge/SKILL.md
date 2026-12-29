---
name: pr-review-merge
description: >
  Review GitHub pull requests in the order given with /pr-review-ste --fix,
  and merge each one once its current head has only P3 findings or none. After
  each merge, merge the base branch into the next PR and check it again. With
  no PR numbers, take the open PRs this session created, else the current
  branch's PR, and confirm them first. Use when the user wants PRs reviewed,
  fixed and merged in turn ("/pr-review-merge 5513 5514 5515",
  "/pr-review-merge", "리뷰하고 차례로 머지", "이 세션 PR 다 머지해"). With
  --no-wait-ci, merge without waiting for pending CI checks
  ("/pr-review-merge --no-wait-ci 5513", "CI 기다리지 말고 머지").
license: MIT
metadata:
  compatibility: Claude Code
  type: execution
  category: review
  maturity: draft
  estimated_time: 20-90 min (depends on CI time and the number of PRs)
hooks:
  Stop:
    - hooks:
        - type: command
          # A project install puts the skill under the project, a personal one under ~/.claude; try each.
          command: 'for d in "$CLAUDE_SKILL_DIR" "$CLAUDE_PROJECT_DIR/.claude/skills/pr-review-merge" "$HOME/.claude/skills/pr-review-merge"; do [ -f "$d/scripts/merge_gate.py" ] && exec python3 "$d/scripts/merge_gate.py" hook; done; exit 0'
---

# PR Review → Merge

**Type:** Execution

## Purpose

Take a set of open pull requests from review to merge, one at a time:

- Review each PR head with `pr-review-ste --fix` and loop until only P3 findings remain
- Merge a PR only when its current head meets a fixed, checkable set of conditions
- Keep the next PR current with the base branch after each merge, and review it again when that changed its files

The merge conditions are states GitHub can show (reviewed head SHA, open
threads, CI, PR state), so a run can be checked after the fact.

---

## When to Use

- Several PRs that split one change must be reviewed, fixed and merged in order
- A session opened PRs and the user wants them all merged once review is clean
- One PR on the current branch should go from review to merge without hand-holding

---

## When NOT to Use

- The user wants a review only, with no merge — use `pr-review-ste`
- Another person's review or approval must come first and is not in yet
- The PRs depend on each other through a stacked base branch that is not the repository's default flow, unless the user names the order
- The PR changes a production deploy and the repository requires a human to merge

---

## Inputs Required

Do not run this skill without:

- [ ] The `pr-review-ste` skill installed
- [ ] `gh` authenticated with rights to push to the PR branches and merge
- [ ] `python3` 3.9+ on `PATH` for the merge gate (without it the gate silently does nothing)
- [ ] A local checkout of the repository, with a worktree per PR branch or permission to create one

Optional but recommended:

- [ ] PR numbers in merge order (without them, the skill picks and confirms them)
- [ ] The CI checks to treat as exempt (e.g., an external analysis service that fails on its own)
- [ ] `--no-wait-ci`: merge without waiting for pending checks. Off unless the user passes it or says not to wait for CI

---

## Output Format

1. Before starting, when no PR numbers were given: one line naming the PRs and their order, then wait for the go-ahead.
2. Per PR: the `pr-review-ste` review and outcome posts on GitHub, any fix commits, and one squash merge whose title and body follow the repository's commit rules (what the PR changed and why).
3. To the user, one table: PR, review rounds, P0–P3 counts of the last round, merge commit (or skipped, or stopped), exempted checks. With `--no-wait-ci`, also how each merged PR's checks stand and which merges used `--admin`.
4. On a stop: the PRs merged, the PR stopped on, and why.

---

## Procedure

With no PR numbers, take the open PRs this session created or pushed to, in
the order they were created; else the open PR of the current branch
(`gh pr view --json number`). Name the PRs and their order and wait for the
user's go-ahead before starting. If there are none, stop and ask for the PR
numbers. Never take PRs the session only mentioned.

Once the list is fixed, start the gate. It keeps the session from stopping
until every PR in the list is merged, closed or a draft:

```bash
python3 <skill-dir>/scripts/merge_gate.py init --repo <owner/repo> --prs <N> [<N> ...] [--exempt "<check name>" ...] [--no-wait-ci]
```

`--exempt` matches a check whose name starts with the text, ignoring case
(`SonarCloud` matches `SonarCloud Code Analysis`; `test` does not match `unit-test`).

Work through the PRs in the order given. For each PR:

Step 1 — Run `/pr-review-ste --fix <N>` on the current head.

Step 2 — If a P0, P1 or P2 finding remained unfixed, or the fix commit fixed one, go back to Step 1 on the new head. After 3 rounds with P0–P2 still found, stop and ask the user.

Step 3 — Merge with `--match-head-commit <head>` only when all of these hold:

- The head is the reviewed head, the fix commit that review's `--fix` pushed, or a base-branch merge after it that Step 4 let through.
- No P0–P2 findings remain.
- Every P3 finding has an outcome post. A review with no findings counts as done.
- No review thread is unresolved. A finding that sits only in the review body is closed by its outcome post.
- Every required CI check passes, except the checks the user exempts. While checks are pending, wait with `gh pr checks <N> --watch`; with `--no-wait-ci`, see below.
- Branch protection does not wait on an approval. If it does, stop and say whose approval it needs.

With `--no-wait-ci`, skip the wait for pending checks only. Before each
attempt, read all checks on the reviewed head with
`gh pr checks <N> --json name,bucket`. Any failure or cancellation outside
the explicit exemptions blocks the merge, even on an optional check.
Read the JSON even on exit 8 (pending) or 1 (failed). A response that
explicitly reports no checks yet is inconclusive and does not justify
`--admin`. Retry lookup errors and stop if you cannot read the checks.

Try the merge without `--admin` first. After each attempt, read the PR state.
Only `MERGED` allows Step 4. A successful command can enable auto-merge or
enter a merge queue while the PR remains open. In that case, leave the queue
and auto-merge settings intact, stop the run and report the pending merge.

If GitHub refuses the normal merge, read the base branch's active rules
(`gh api repos/<owner/repo>/rules/branches/<base>`), classic protection
(`gh api repos/<owner/repo>/branches/<base>/protection`) and the PR's
`reviewDecision`. A 404 "Branch not protected" on the second endpoint
only rules out classic protection.

- If pending required checks are the only unmet rule, recheck Step 3 and merge with `--admin --match-head-commit <head>`. If GitHub refuses that too, wait for the checks and repeat Step 3.
- If another rule is unmet (an approval, a merge queue) or you cannot verify the rules, stop without using `--admin`. Report the blocker.

Step 4 — After a merge, merge the base branch into the next PR, resolve conflicts, and push. If the merge commit changed files the PR touches, run `/pr-review-ste --fix --since <head before the merge> <N>` and apply Step 2 to its findings. Otherwise go to Step 3 on the new head.

Skip a PR that becomes a draft or is closed, and say so.

When a CI check fails because of this PR, fix it, push, and go back to Step 1.
With `--no-wait-ci`, run that check's command locally before the push, since
the merge will not wait for its new result.
Stop and ask the user when a conflict needs a product decision, or when a CI
check fails for a reason this PR did not cause. For every stop in Steps 2–4,
including a pending merge or an unmet or unverifiable rule in Step 3,
release the gate with the reason before reporting.

```bash
python3 <skill-dir>/scripts/merge_gate.py stop --reason "<why>"
```

With `--no-wait-ci`, run `merge_gate.py status` once before the final report,
including when the run stops after an earlier merge. Report failed, pending,
skipped, exempt and missing results for each merged PR. Do not wait for them
or push a fix to the base branch.

Done when every PR not skipped is MERGED and the head right before each merge
commit met Step 3.

---

## Guardrails

- Invoking this skill approves the merges it makes. Make no other merge, and never merge a PR outside the confirmed list.
- Never merge a head that Step 3 did not clear; `--match-head-commit` stops a merge when someone pushed meanwhile.
- Never force push, rebase a shared branch, or skip hooks.
- Never lower a finding's priority to reach a merge; `pr-review-ste` sets priorities.
- Never treat a CI failure as exempt unless the user named that check. `--no-wait-ci` covers pending checks only.
- Never use `--admin` without `--no-wait-ci`, or to pass a rule other than a pending required check: it also bypasses approvals.
- With no PR numbers, post nothing and push nothing before the user confirms the list.
- Stop on a product decision, an unrelated CI failure, a required approval, or three rounds of P0–P2. Follow the additional Step 3 stops with `--no-wait-ci`.
- Never release the gate (`merge_gate.py stop`) to end a run that can still continue; release it only for a stop this procedure names.

---

## Failure Patterns

Common bad outputs:

- Merging after a base-branch merge changed the PR's files, without reviewing again
- Merging a PR whose only review covers an older head
- Looping forever because each P3 fix moves the head and the reviewed-head check fails
- Waiting forever on a PR that became a draft or was closed
- Reviewing or pushing to PRs the session only mentioned
- Reporting a PR merged with `--no-wait-ci` as passing CI while its checks are pending or not reported yet
- Reporting "done" while a later PR in the list was never merged

---

## Example 1 (Minimal Context)

**Input:**

```text
/pr-review-merge
```

The current branch has one open PR, #5520. The session created no PR.

**Output:**

> 대상: #5520(현재 브랜치). 진행할까요?

After the go-ahead: the review finds one P3, `--fix` fixes it, CI passes, and
#5520 is squash-merged.

| PR | Rounds | P0 | P1 | P2 | P3 | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| #5520 | 1 | 0 | 0 | 0 | 1 | merged `a1b2c3d` |

---

## Example 2 (Realistic Scenario)

**Input:**

```text
/pr-review-merge 5513 5514 5515, SonarCloud는 무시해
```

Three PRs split one refactor and touch overlapping files.

**Output:**

The gate starts with the exempt check:

```bash
python3 <skill-dir>/scripts/merge_gate.py init --repo <owner/repo> --prs 5513 5514 5515 --exempt SonarCloud
```

1. #5513: one P3 found and fixed; CI passes except SonarCloud (exempt); merged.
2. #5514: merging the base branch conflicts in five files the PR touches. Conflicts resolved and pushed; `--since` reviews those five files with no findings; merged.
3. #5515: same as #5514, with 19 conflicts; merged.

| PR | Rounds | P0 | P1 | P2 | P3 | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| #5513 | 1 | 0 | 0 | 0 | 1 | merged `e4a3af1` |
| #5514 | 2 | 0 | 0 | 0 | 0 | merged `cd73ffd` |
| #5515 | 2 | 0 | 0 | 0 | 0 | merged `d7f654f` |

Exempted: SonarCloud Code Analysis.

---

## Example 3 (Without Waiting for CI)

**Input:**

```text
/pr-review-merge --no-wait-ci 5530 5531
```

**Output:**

```bash
python3 <skill-dir>/scripts/merge_gate.py init --repo <owner/repo> --prs 5530 5531 --no-wait-ci
```

1. #5530: one P2 found and fixed; the second round finds nothing. `lint` is still queued; merged without `--admin`, since the base branch requires no check.
2. #5531: merging the base branch changes no file the PR touches. No findings; merged while `lint` and `build` are pending.

After the last merge, `merge_gate.py status` prints:

```text
<owner/repo> status=running
#5530 merged — failing checks: lint
#5531 merged — pending checks: lint, build
```

| PR | Rounds | P0 | P1 | P2 | P3 | Result | Checks after the merge |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| #5530 | 2 | 0 | 0 | 0 | 0 | merged `b7c1d20` | `lint` failed |
| #5531 | 1 | 0 | 0 | 0 | 0 | merged `f03a9e8` | `lint`, `build` pending |

`--admin`: not used.

---

## Notes

- Depends on `pr-review-ste` for review, priorities, fixes and outcome posts.
- The re-review in Step 4 covers only the files the base-branch merge changed (`pr-review-ste --since`).
- The Stop hook in the frontmatter runs `merge_gate.py hook` whenever the session tries to stop. It reads GitHub (PR state, merge conflicts, unresolved threads, required checks by default, all failures with `--no-wait-ci`, minus explicit exemptions) and blocks the stop with what is left on the first open PR. It does nothing when the session has no run, when the run is done or released, while a background task runs (its end resumes the session), or when GitHub cannot be read. After 30 blocks with no new merge it releases the run on its own.
- The run's state lives in `~/.claude/pr-review-merge/<session id>.json`. `merge_gate.py status` prints what still holds each PR. `init` removes state files older than a week.
