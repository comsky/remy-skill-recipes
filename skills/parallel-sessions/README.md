# Parallel Sessions

Move a session's remaining work into new agent sessions on the same machine,
and run the independent parts at the same time.

This skill:

- Re-checks every item first and drops what is already merged or under way elsewhere
- Puts items that write the same files into one session, in order
- Holds items that wait on another, and names the event that unblocks them
- Writes a brief per session that stands on its own: goal, known facts, decisions, boundaries with the other sessions, completion conditions
- Starts the sessions without asking again, and reads each result before counting it as started
- Allows no merge, deploy or public post that the user did not allow

---

## Why

Independent issue numbers do not mean independent work. Two sessions that edit
the same function end in conflicts, a session cut from the default branch lacks
commits that are not merged yet, and a host may refuse starts over its limit.
This skill checks those before starting and reports what did not start.

---

## Procedure

1. **Scope** — the items named, or the unfinished work this session decided on
2. **Re-check** — issues, PRs, branches, running sessions
3. **Map** — files each item writes, what it waits for, what it shares
4. **Group** — same files together, blocked items held, the rest in parallel
5. **Brief and start** — check existing owners and launch in order within the user's limit
6. **Report** — confirmed starts, unconfirmed requests, held items with reasons and completed work

---

## Usage

```text
/parallel-sessions
/parallel-sessions acme/api#131 acme/web#88
```

---

## Files

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Procedure, brief format, guardrails, examples |
| [regression-cases.md](references/regression-cases.md) | Simulated launches and expected reports |

---

## Metadata

- **Type:** Execution
- **Category:** automation
- **Maturity:** draft
- **Automatic starts** require a host tool such as `start_session`. Without one, the skill prints manual briefs with the repository and base.
- **Related:** [remote-handoff](../remote-handoff/) for another machine or account, [archive-done-sessions](../archive-done-sessions/) to check on the started sessions and archive the finished ones
