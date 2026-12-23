# Archive Done Sessions

Check the sessions this session started, archive the finished ones, and report
what the others still need.

This skill:

- Checks descendants by default. An ancestor or sibling needs an explicit request. This session always stays.
- Reads each session's last report and checks every PR and issue it names
- Finds what archiving would lose: uncommitted or unpushed work, ignored files, files kept only in a temporary folder
- Keeps a session whose follow-up work is recorded nowhere
- Archives what passes without asking again, from the lowest session up
- Does not merge, post, file issues, stop sessions or start new ones

---

## Why

Idle does not mean finished. A session can wait for an answer, have a second PR
open in another repository, or hold the only copy of a backup, while the list
shows a merged PR. Archiving can also delete its worktree and archive the
sessions under it. This skill checks those first, and gives the same state the
same verdict each time.

---

## Procedure

1. **Scope** — identify targets and check which other sessions the host would affect
2. **Read** — the full task history or a verified inventory and all later messages
3. **Check** — PRs, issues and other results at their source
4. **Judge** — what archiving would lose, then one verdict per session
5. **Archive** — only the done ones, from the bottom up, reading every result
6. **Report** — archived, kept and why, refused by the host, work still to do

---

## Usage

```text
/archive-done-sessions
/archive-done-sessions export-api load-test
```

To see where the sessions stand without archiving any, ask only for the status.

---

## Files

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Procedure, verdicts, guardrails, examples |
| [regression-cases.md](references/regression-cases.md) | Simulated session lists and expected results |

---

## Metadata

- **Type:** Execution
- **Category:** automation
- **Maturity:** draft
- **Requires** host tools that list, read and archive sessions. Without the last one, the skill lists the sessions that are ready to archive.
- **Related:** [parallel-sessions](../parallel-sessions/) starts the sessions this skill checks
