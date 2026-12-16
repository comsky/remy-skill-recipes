# Remote Handoff

Write the brief that hands coding work to an agent on another machine or
account, and the checklist for verifying the result here after the merge.

This skill:

- Refreshes the facts first: issue state, every PR and branch that touches it, default branch
- Replaces what the receiver cannot open (local paths, private pages, memory, unpushed branches) with content or repository citations
- Splits each item at the merge: code and tests go to the receiver, deployed checks stay here
- Separates confirmed facts, each with a source, from assumptions
- Asks for PR links, the merge order and a "waiting for verification" section back
- Starts no agent and posts nothing; the user pastes the brief

---

## Why

"Summarize this session so another one can work on it" does not say who reads
the summary. An agent on another account cannot open local files or private
links, may try to deploy or claim a live check, and returns nothing the first
session can verify against.

---

## Procedure

1. **Scope** — the work named, or the unfinished work this session decided on
2. **Refresh** — issues, the PRs and branches on them, default branch; drop what is done or under way
3. **Visibility** — fix everything the receiver cannot see
4. **Split** — receiver's completion conditions, this session's checks
5. **Write and check** — search the brief for local paths and private links

---

## Usage

```text
/remote-handoff
/remote-handoff acme/api#131 acme/web#88
```

---

## Files

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Procedure, output structure, guardrails, examples |

---

## Metadata

- **Type:** Execution
- **Category:** automation
- **Maturity:** draft
