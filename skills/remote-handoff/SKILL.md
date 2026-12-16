---
name: remote-handoff
description: >
  Write the brief that hands this session's coding work to a coding agent on
  another machine or account, which cannot see this conversation, local files,
  memory or the deployment environment, and write the checklist this session
  uses to verify the result in the deployed environment after the merge. The
  receiver implements and opens pull requests; deploy and cluster checks stay
  here. Use when the user wants to pass work to a remote machine, another
  account or a session without cluster access, or asks for a summary another
  session can work from ("/remote-handoff", "원격 머신에 넘길 인계문 써 줘",
  "다른 계정 세션에 맡길 거야", "다른 세션에서 작업할 수 있게 정리해줘",
  "구현은 원격에서 하고 검증은 여기서 할게"). It starts no agent and posts
  nothing: the user pastes the brief. Not for launching an agent on this
  machine, and not for a status report on the session.
license: MIT
metadata:
  compatibility: Claude Code, Cursor
  type: execution
  category: automation
  maturity: draft
  estimated_time: 3-10 min
---

# Remote Handoff

**Type:** Execution

## Purpose

Split work between two places that see different things:

- **The receiver** (an agent on another machine or account) writes the code and opens the pull requests.
- **This session** verifies the merged result where the deployment environment is reachable.

A plain summary fails here. It points at files and links the receiver cannot
open, leaves open who deploys and verifies, and asks for nothing back. This
skill writes two things instead: a brief that stands on its own, and a
verification checklist that stays here.

---

## When to Use

- The implementation goes to a remote machine, another account, or a session without cluster access
- The user wants to pick the work up again here after the merge, to verify it in a deployed environment
- The user asks for a summary that another session can work from, and that session does not share this machine

---

## When NOT to Use

- The receiver should be started now on this machine — use a skill or tool that launches agents
- The user asks where this session stands or whether it can be closed — that is a status report
- The work is not decided yet: the user still has to choose an approach the receiver would need
- The pull requests are already merged and only verification is left — run the checklist

---

## Inputs Required

Do not run this skill without:

- [ ] Work to hand over: issues, a plan, or a decision in this conversation
- [ ] Read access to the repositories involved, to check the facts the brief states

Optional but recommended:

- [ ] Issue numbers or a part of the work, when only some of it is handed over
- [ ] What the receiver can reach, when it differs from the default below

By default the receiver can read and push to the repositories on the Git host
and open public links. It cannot open anything else.

---

## Output Format

Write in the user's language, in the reply, in this order. Before the brief,
add a short note only for what the user must do or know first: a branch to
push, work that turned out to be done or already under way. Add nothing else.

Use the same `<item>` in both parts and in dependencies. Use `owner/repo#N` for an issue or `owner/repo — short task name` for agreed work without an issue.

1. **The brief**: one fenced block the user can paste as it is. Use a longer fence when the brief contains fenced code. Sections, in this order; leave out a section that would be empty:

```text
# <What is to be built, as a goal>

## Where you work
<What the receiver has and lacks. Implement and open PRs only. Do not deploy, open a cluster, or claim a live check.>

## Work, in order
1. <item> — <what to do>
   - Done when: <a condition the receiver can check with code and tests; when the issue states it, point there and add only what differs>
   - Depends on: <item or nothing>

## What is known
### Confirmed
- <fact> (<owner/repo@commit path:line, PR or issue>)
### Assumed, check before relying on it
- <claim> — <why it is not confirmed, and how to check>

## Decisions already made
- <decision> — <reason; what was ruled out>

## Out of scope
- <work, and the issue or person that has it>

## Rules
- <rule that binds this work and is not in the repositories>

## Send back
- PR links, and the order to merge them
- In each PR body, a "waiting for verification" section: what must be checked in a deployed environment, before or after the deployment, and what was not tested
- Anything that turned out different from this brief
```

2. **The checklist**, outside the block, for this session. One line per check, checks to run before deployment first:

```text
- [ ] <item> · <environment> · <before | after> deployment · <what to do> → <what must be seen>
```

---

## Procedure

Step 1 — Fix the scope. Take the work the user named. With none named, take the unfinished work this session decided on, not everything it mentioned. Ask only when two readings would send different work.

Step 2 — Refresh the facts. The conversation may be days old, and the work may have moved since. Fetch each repository and read its current default branch. For each item:

- Read the issue state, body, comments and assignee if there is an issue.
- Find open, closed and merged PRs in each involved repository. Start with `gh search prs --repo <owner/repo> --match title,body,comments --limit 100 <N>` for the issue number. Check the full reference on each hit. A partial fix may mention the issue without closing it. For work without an issue, search by task terms and inspect changes to the relevant files.
- If the search fills the limit, split it into smaller creation date ranges where possible. If coverage remains uncertain, flag the gap and hold that item for confirmation.
- List pushed branches with `git for-each-ref --sort=-committerdate --format='%(committerdate:iso8601) %(refname)' refs/remotes/origin`. Skip the symbolic HEAD and the default branch. For each branch, use `git diff --name-only <default-ref>...<branch-ref> --` to find overlap even when its name has no issue number. Inspect the actual changes on matches by name or file before deciding what they cover.

Then sort it:

- **Done**: drop it, and state in "Confirmed" what now exists. For an issue done in part, hand over only the rest and name what is finished.
- **Under way**: an open PR or a recent branch covers it. Put it under Out of scope and say so in the note before the brief. The account does not tell who is on it when several sessions share one. When most of the work is under way, it was probably handed over already: stop and ask the user whether to continue that work or leave it.
- **Not started**: it goes in the brief.

A fact you cannot check again moves to "Assumed".

Step 3 — Find what the receiver cannot see, and fix each one:

- **Local prerequisites**: inspect the working tree, including untracked files, and the unpushed commits. A push omits uncommitted changes. Ask before committing or pushing. Cite the branch and commit only after verifying the remote contains the required changes. If they remain local, hold dependent work and tell the user what is missing.
- **Local paths, scratch files, memory, conversation and private links** (including links in cited issues): prefer a source the receiver can open. Otherwise summarize only what the receiver is authorized to see. Omit restricted details. If sharing permission is unclear, ask before including the material and hold any work that needs it.
- **Rules kept only in this machine's user settings**, such as who may merge or post comments: state the ones that bind this work. The receiver gets the rules committed in the repositories on its own, so leave those out; when unsure whether a rule is committed, state it.

Step 4 — Split each item at the merge. What code and tests can show is the receiver's "Done when". What needs a deployed environment goes in the checklist, including what must be checked there before the change is deployed. An item with nothing to check there gets no checklist line.

Step 5 — Write the brief. Say what and why, and leave how to the receiver unless it was decided here.

Step 6 — Check the brief as text. Write it to a temporary file and search it:

```bash
grep -nE '/Users/|/home/|/private/|/tmp/|~/|localhost|127\.0\.0\.1|claude\.ai/|notion\.|\[\[' <brief-file>
```

Each hit is either rewritten or kept because the receiver can open it. Then read it once as someone with no history: every "it", "above" and short name must resolve inside the brief.

Step 7 — Print both parts. Then follow the user's own rule for sessions that wait on delegated work, if there is one (a sidebar section, a label).

---

## Guardrails

- Print the brief; do not send it, start an agent, comment on an issue or push a branch without the user's word.
- Put no credential, token, kubeconfig or internal address in the brief. It goes to another account.
- Do not hand over a claim as confirmed unless it has a source the receiver can open.
- Give the receiver no step that needs the deployment environment, and do not let it report one as done.
- Do not say the receiver has access to a private repository unless the user said so; state it as an assumption.
- If the work is not decided, say what is missing instead of writing a brief that hides it.

---

## Failure Patterns

Common bad outputs:

- A summary of the conversation in place of work with completion conditions
- Links to private pages or local paths that the receiver cannot open
- An issue listed as open work after someone closed or took it
- Work handed over twice, because the merged PRs only referred to an issue that is still open
- "Verify on the cluster" inside the receiver's steps
- A guess written as a fact, which the receiver then builds on
- A checklist that says "check that it works" and names no environment or expected result

---

## Example 1 (Minimal Context)

**Input:**

```text
/remote-handoff acme/api#120
```

**Output:**

````text
# 주문 목록 API가 잘못된 page 값을 422로 거절한다

## 작업 환경
GitHub 저장소만 볼 수 있다고 보고 썼습니다. 구현과 PR까지만 합니다. 배포와 실서버 확인은 하지 않습니다.

## 작업 순서
1. acme/api#120 — `GET /orders`의 `page`가 1보다 작으면 422를 돌려줍니다.
   - 완료 조건: `page=0`과 `page=-1`이 422를 받는 테스트가 통과합니다.
   - 선행 작업: 없음

## 알려진 것
### 확인한 사실
- `page`를 검사하지 않고 offset을 계산합니다 (acme/api@4f1c2ab `src/orders/list.py:38`).

## 돌려줄 것
- PR 링크
- PR 본문의 "배포 검증 대기" 절에 배포 후 확인할 항목과 시험하지 않은 것을 적습니다.
- 이 인계문과 달랐던 점
````

이 세션에서 확인할 항목:

- [ ] acme/api#120 · staging · 배포 후 · `GET /orders?page=0` 호출 → 422와 `page` 오류 메시지

---

## Example 2 (Realistic Scenario)

**Input:**

```text
구현은 원격 머신의 다른 계정에서 하고 머지 후 검증은 여기서 할게. 넘길 인계문 써 줘.
```

The user authorized sharing the button rules from a private design page.
The session compared the page with the code and filed
acme/api#131, acme/web#88 and acme/web#89. Since then an open PR, acme/web#93,
has started on acme/web#89. The branch `feat/export-schema` in acme/api is not pushed.

**Output:**

> 먼저 할 일: acme/api의 `feat/export-schema`가 푸시되지 않아 받는 쪽이 볼 수 없습니다. 푸시할까요? acme/web#89는 열린 PR acme/web#93에서 진행 중이라 넘기지 않습니다.

After the user agrees and the branch is pushed:

````text
# 보고서를 CSV로 내보낸다 (API와 화면)

## 작업 환경
GitHub 저장소만 볼 수 있고 두 저장소에 푸시할 수 있다고 보고 썼습니다. 구현과 PR까지만 합니다.
배포, 클러스터 접속, 실서버 확인은 하지 않고 PR 본문에 남깁니다.

## 작업 순서
1. acme/api#131 — `GET /reports/{id}/export`를 만듭니다. `feat/export-schema`(9be02d1)에서 이어서 합니다.
   - 완료 조건: 응답 스키마가 OpenAPI에 있고, 권한이 없는 사용자가 403을 받는 테스트가 통과합니다.
   - 선행 작업: 없음
2. acme/web#88 — 보고서 화면에 내보내기 버튼을 넣습니다.
   - 완료 조건: 성공, 403, 시간 초과를 다루는 화면 테스트가 통과합니다.
   - 선행 작업: acme/api#131

## 알려진 것
### 확인한 사실
- 보고서 권한은 `can_read_report`로 판정합니다 (acme/api@77d0e1c `src/reports/access.py:21`).
### 추정이라 먼저 확인할 것
- 10만 행이 넘으면 게이트웨이 제한 시간을 넘길 수 있습니다. 코드만 보고 추정했습니다. 스트리밍 응답인지 먼저 확인합니다.

## 정해진 것
- 파일은 서버가 만듭니다. 화면에서 만들면 페이지에 불러온 행만 나가기 때문에 제외했습니다.
- 디자인 문서에서 옮긴 규칙: 버튼은 보고서 제목 오른쪽에 두고, 만드는 동안 비활성으로 바꿉니다.

## 범위 밖
- acme/web#89(예약 내보내기): 열린 PR acme/web#93에서 진행 중입니다.

## 규칙
- PR을 머지하지 않습니다. 이슈에 댓글을 달기 전에 사용자에게 확인합니다.

## 돌려줄 것
- PR 링크와 머지 순서
- 각 PR 본문의 "배포 검증 대기" 절에 배포 전과 후에 확인할 항목을 나누고 시험하지 않은 것을 적습니다.
  - API 배포 전에는 10만 행 이상인 보고서가 있는지 확인해야 한다고 적습니다.
  - API 배포 후에는 대용량 내보내기의 시간과 행 수, 권한이 없을 때의 403 응답을 확인 항목으로 적습니다.
  - 화면 배포 후에는 CSV의 한글 표시를 확인 항목으로 적습니다.
- 이 인계문과 달랐던 점
````

이 세션에서 확인할 항목:

- [ ] acme/api#131 · staging · 배포 전 · 가장 큰 보고서의 행 수를 셈 → 시험에 쓸 10만 행 이상 보고서가 있음
- [ ] acme/api#131 · staging · 배포 후 · 10만 행 보고서를 내보내기 → 제한 시간 안에 끝나고 행 수가 일치
- [ ] acme/api#131 · staging · 배포 후 · 권한이 없는 계정으로 호출 → 403
- [ ] acme/web#88 · staging · 배포 후 · 버튼으로 내려받기 → 한글이 깨지지 않은 CSV

---

## Notes

When the pull requests come back, start from the checklist and from each PR's
"waiting for verification" section. The PR body is the copy that outlives this
session, so compare the two and add what either one misses.
