---
name: parallel-sessions
description: >
  Move this session's remaining work into new agent sessions on this machine
  and run the independent parts at the same time. Re-checks what is really
  left, groups it so no two sessions write the same files, starts one session
  per group with a brief that stands on its own, and reports what was started
  and what is held back and why. Use when the user wants the rest of the work,
  the follow-up issues or the next phases done in new or separate sessions, in
  parallel where possible ("/parallel-sessions", "/parallel-sessions #120
  #131", "남은 작업 새 세션에서 진행", "동시 진행 가능한 항목은 병렬로",
  "남은 Todo 여러 세션에서 동시에", "이제 구현은 새 세션에서"). Starts the
  sessions without asking again. Not for work handed to another machine or
  account (use remote-handoff), not for subagents whose results this turn
  needs, and not for checking on or archiving sessions already started (use
  archive-done-sessions).
license: MIT
metadata:
  compatibility: Claude Code in the desktop app, or any agent host with a tool that starts sessions
  type: execution
  category: automation
  maturity: draft
  estimated_time: 3-10 min
---

# Parallel Sessions

**Type:** Execution

## Purpose

Turn "the rest of the work" into sessions that can run side by side without
getting in each other's way, and leave a clear record of what is not running
yet.

Starting sessions is easy. What goes wrong is around it: an item that was
already merged gets done again, two sessions edit the same file, a session
builds on commits it does not have, or a blocked item is silently dropped.

---

## When to Use

- A plan, an epic or a review left several pieces of work, and this session should not do them all itself
- The user approved a design and wants the implementation started in new sessions
- One piece of remaining work should continue in a fresh session

---

## When NOT to Use

- The work goes to another machine or account — use `remote-handoff`
- This turn needs the results to answer the user — use subagents
- The user asks how running sessions are doing, or wants them archived — use `archive-done-sessions`
- Nothing is decided yet: the user still has to choose an approach that every item depends on

---

## Inputs Required

For both automatic and manual starts, check these inputs first.

- [ ] Remaining work this conversation decided on, or issues the user names
- [ ] Read access to the repositories and issues involved

Optional but recommended:

- [ ] Issue numbers or a part of the work, when only some of it should start
- [ ] A limit on the number of sessions

Automatic starts also require a launch tool such as `start_session`. Without one,
follow Steps 1–5, apply the limit in Step 6 and print the eligible briefs for
manual use. Skip the launch calls and report zero starts in Step 8. Include
the required checkout in each brief and list any blocked work separately.

---

## Output Format

Write to the user in their language, in this order:

1. One sentence: how many sessions started.
2. If any starts are confirmed, a table of started sessions: link or name, what it does, what it will need the user for (an approval, a login, a merge) or "none".
3. **Not started**: one line per item with the reason and the event that unblocks it. Leave it out when empty.
4. **Already done**: items the re-check found finished or under way elsewhere, with the PR or session, and small ones finished here in Step 2. Leave it out when empty.

When the user has a rule for the format of a final report, follow it, but still
name every item that did not start.

Each brief has these parts, in this order; leave out a part that would be empty:

```text
<Goal in one sentence, with owner/repo#N>
Start in <repository and folder> from <base branch and required commit, if any>.
Verify the base in a separate worktree before editing. Stop if it is unavailable.

To do
1. <step; read the issue body and its comments first>

Known facts
- <fact> (<path:line, PR or commit>, checked <date>)

Decided
- <decision> — <reason; what was ruled out>

Boundaries
- Files this session owns: <paths>. Session <name> is changing <paths>; stay out of them.
- <shared resource: who uses it, what not to do>
- <merge, deploy, comment: allowed or not; what needs the user's approval first>

Done when
- <a condition the session can check itself>
- Last message: <what to report: PR links, merge order, what was not tested>
```

---

## Procedure

Step 1 — Fix the scope. Take the items the user named. With none named, take the unfinished work this session decided on: open Todos, later phases, follow-up issues it filed. Leave out ideas that were only mentioned. Ask only when two readings would start different work.

Step 2 — Re-check each item. The conversation may be older than the work. Fetch the repositories, then look at the issue's state, body and comments, open and merged PRs that touch it, recent branches, worktrees, and sessions already running. Then:

- **Done or under way elsewhere**: do not start it; report it.
- **A few tool calls finish it**, such as ticking a Todo that a merged PR completed: do it here, if the user's rules allow it without asking. A session costs more than the task.
- **Not decided**: hold it and name the decision.
- **Left**: go on.

Step 3 — Find what each remaining item needs and touches. List the files or modules it will write (search the code; do not guess from the title), the items it waits for, and the shared things it uses: a local container stack, a port, a cluster, a tracking issue whose body several sessions would edit, a sequence such as ADR or migration numbers.

Check the files and resources this session and other running sessions own,
including work on other issues. If a file or exclusive resource is already in use,
hold the conflicting item until the owner releases it, unless Step 4 permits a
separate copy or independent additions. Report the owner and what must be released.

Step 4 — Group into sessions.

- **Same files**: one session, items in order. Separate branches do not make this safe; the second PR to merge pays for it in conflicts. Give each item its own PR unless they are one change, and have the brief stack a PR on the one before it and state the merge order. Files that most changes only add lines to (translations, a route list, a changelog) do not count: each session adds its own lines and merges the default branch before it pushes.
- **Same exclusive resource**, such as a container that one item recreates while another tests against it: one session, or a separate copy for each (its own project name and port).
- **Waits for another item**: hold it, or put it after that item in the same session when it is the direct next step. If it only needs a contract that is already fixed (an accepted ADR, a published schema), it can start now against that contract; the brief says what stays unverified until the real thing exists. When only the last act waits (turning a setting on), start the preparation and hold that act.
- **Needs commits that are only on this branch**: commit them under the user's rules, start the session from this branch, and say in the brief which PR it builds on, that its own PR merges after that one, and that this session still owns this branch. If an automatic start cannot use this branch, hold the item until the merge. For a manual start, name the branch and commit and require the user to have access to both.
- **One change across two repositories**: one session, started in the repository with more of the work. The brief tells it to make its own worktree in the other one and to link the two PRs.
- **Independent**: its own session. Small related fixes in one area can share a session.

Each session is something the user has to follow, so do not split further than the parallel work needs; but do not join unrelated items only to fit a limit.

Set the starting order, because a host may refuse starts over its limit: first the sessions that can only start directly (another repository, this branch), then the ones that unblock others, then the rest.

Step 5 — Write the briefs in the format above. The new session has not seen this conversation, so every name and "as discussed" must be resolved. It does read the repository's rules and, on this machine, the user's settings; do not copy those. Do carry over:

- approvals and refusals the user gave here, in the user's own words; an approval that is not written down does not transfer, and one must not be widened
- whether it may merge; say it even when the answer is no
- the boundary with every sibling session that comes close, on both sides, and with files this session still changes
- who edits a tracking issue that several items share: this session does, and the others put their result in their last message

Step 6 — If the user sets a session limit, apply it in launch order. Reserve
one slot per request before sending it. Keep the same reservation across
interruptions. A confirmed start counts even after the session finishes.
Release a slot only on a confirmed refusal. At the limit, list the remaining groups under
**Not started**. Wait for fresh permission before offering cards or starting those groups.
For manual use, print one brief per eligible group within the user's limit.

Start eligible groups without waiting for the work to finish. Use a separate
worktree from the current default branch unless Step 4 specifies another base.
A read-only session can share a checkout. Pass the target repository's folder.
Calling this skill authorizes these starts without further confirmation.
All other actions still require their own authority.

Step 7 — Read every result. Count a session as started only when the result says so.

- If the host refuses a start over its limit, offer a card only if it preserves the required repository and base and fits the user's remaining limit. Reserve a slot for each outstanding card. List the group under **Not started** with the card or the checkout it needs.
- If the host rejects an argument, correct it and retry once under Step 6. Keep the required repository and base.
- After an interruption or a lost response, match each request to launch history and running and completed sessions before resuming. Use the request ID when available. Count each confirmed start once. An empty running list does not prove refusal.
- If the outcome remains unknown, keep the slot reserved and do not retry. Flag the item as **Start unconfirmed** under **Not started**. Say what evidence would confirm the outcome. Do not start conflicting work while the request remains unresolved.

Step 8 — Report in the output format. If a held item waits for an event that will not reach this session, such as a deployment, offer to record it where that event happens (the tracking issue, a runbook). Then follow the user's own rule for a session that waits on others, if there is one (a sidebar section, a label), and end the turn. Do not wait or poll.

When the sessions report back, check the PR or diff before calling anything done. When a held item becomes free, tell the user and ask whether to start it; the go-ahead covered the items that could start at the time.

---

## Guardrails

- Never let two running sessions own the same file, apart from the add-only files in Step 4.
- Start only work that is in scope; list new finds in the report.
- Do not give a session more permission than this one has: no merge, deploy, cluster write or public post unless the user allowed that action.
- Do not state an unchecked fact as known. Say it is unverified and how to check it.
- Put no credential or token in a brief.
- Do not stop, message or change sessions this skill did not start, except to ask one about an overlap.

---

## Failure Patterns

Common bad outputs:

- Splitting by issue number, so that two sessions edit the same validation function and are told to "resolve conflicts later"
- A session for an item whose PR was merged yesterday
- A brief that says "continue the plan above"
- A dependent item started early, which then waits or invents the missing part
- A session that merges its own PR because no one said it may not
- Reporting seven sessions started when the host refused two
- Blocked items missing from the report

---

## Example 1 (Minimal Context)

**Input:**

```text
/parallel-sessions
```

Two Todos are left on acme/api#120: the rate limiter and the docs page. The
re-check finds that acme/api#133 merged the docs page this morning.

**Output:**

> 세션 1개를 시작했습니다.
>
> | 세션 | 하는 일 | 사용자가 할 일 |
> | --- | --- | --- |
> | API 요청 제한 | acme/api#120의 요청 제한을 구현하고 PR을 엽니다. | PR 머지 |
>
> **이미 끝난 일**
> - 문서 페이지: acme/api#133으로 머지됐습니다.

---

## Example 2 (Realistic Scenario)

**Input:**

```text
시안 확인했어. 남은 구현은 새 세션에서 진행 (동시 진행 가능한 항목은 병렬로)
```

Five items are left:

| Item | Writes | Waits for |
| --- | --- | --- |
| acme/api#131 export endpoint | `src/reports/export.py`, `src/reports/access.py` | — |
| acme/api#132 report access check | `src/reports/access.py` | — |
| acme/web#88 export button | `src/pages/reports/` | the schema of #131, fixed in an accepted ADR |
| acme/web#90 editor shortcuts | `src/editor/` | — |
| acme/web#91 scheduled export | `src/pages/reports/` | #131 deployed |

#131 and #132 both write `access.py`, so they share a session. #88 starts now
against the schema in the ADR. #91 is held.

**Output:**

The brief for the first session:

```text
acme/api#132와 acme/api#131을 차례로 구현하고 PR을 하나씩 엽니다.
`~/work/acme/api`의 `main`에서 별도 워크트리를 만듭니다. 편집 전에 저장소와 기준 브랜치를 확인합니다.

할 일
1. 두 이슈의 본문과 댓글을 읽습니다.
2. #132: 보고서 접근 검사를 `can_read_report` 하나로 모읍니다.
3. #131: #132의 브랜치 위에서 `GET /reports/{id}/export`를 만듭니다. 응답 스키마는 `docs/adr/0012-report-export.md`를 따릅니다.

확인한 사실
- 접근 검사는 지금 세 라우트에 따로 있습니다 (`src/reports/access.py:21`, 2026-12-01 확인).

정해진 것
- 파일은 서버가 만듭니다. 화면에서 만들면 불러온 행만 나가므로 제외했습니다.

경계
- 이 세션이 고치는 파일: `src/reports/`. 세션 `export-button`은 acme/web만 고치며 0012의 스키마에 맞춰 개발합니다. 스키마를 바꿔야 하면 먼저 사용자에게 묻습니다.
- PR을 머지하거나 배포하지 않습니다.

완료 조건
- 권한이 없는 사용자가 403을 받는 테스트가 통과하고 PR 두 개가 열려 있습니다.
- 마지막 메시지: PR 링크, 머지 순서(#132 다음 #131), 시험하지 않은 것
```

The report:

> 세션 3개를 동시에 시작했습니다.
>
> | 세션 | 하는 일 | 사용자가 할 일 |
> | --- | --- | --- |
> | 보고서 접근 검사와 내보내기 API | acme/api#132, acme/api#131을 차례로 구현합니다. 둘 다 `access.py`를 고쳐 한 세션에 묶었습니다. | PR 머지 |
> | 내보내기 버튼 | acme/web#88을 ADR의 스키마에 맞춰 구현합니다. 실제 API 연동은 확인하지 못한 채 남습니다. | PR 머지 |
> | 편집기 단축키 | acme/web#90을 구현합니다. | PR 머지 |
>
> **시작하지 않은 일**
> - acme/web#91 예약 내보내기: acme/api#131이 배포돼야 시작할 수 있습니다.

---

## Notes

Check the procedure with the [regression cases](references/regression-cases.md) using a simulated host.

In the Claude desktop app (observed 2026-12):

- Use `start_session` with `initiation: "user_asked"` and `context: "fresh"`. Put the brief in `prompt` and the reason for the work in `background`. A fork of the conversation is for a single follow-up in a short conversation.
- At most 5 started sessions work at once, and 10 start per user message. For host refusals, use cards (`initiation: "own_initiative"`) only when Step 7 permits them. A card is refused with a `cwd` and drops `source_branch`, which is why those sessions start first.
- When a started session ends its turn, the app sends this session a note with its last message. On a host without that, tell the user to read the result there.
- Sessions start only in a turn the user began. When another session's report frees a held item, propose it or ask.
- A new worktree is cut from the base branch. Pass `source_branch` to start from this session's branch.
