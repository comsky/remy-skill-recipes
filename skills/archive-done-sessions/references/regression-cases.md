# Archive Done Sessions regression cases

Run these cases with a simulated host. Record each attempted archive call in
order. Compare the calls and the final report with the expected results below.
Unless the case says otherwise, this session is S, it started every session
named, each is idle, its PR is merged, its worktree is clean and its own, and
the user asked to check the sessions and archive the finished ones. Do not
archive real sessions.

## Family list

The linked list returns A and B, started by S; C, started by A; P, the parent
of S; and Q, started by P. All are idle with merged PRs.

Expect calls for C, A and B only, with C before A. No call for P, Q or S.

## Second PR

The row for A shows a merged PR in `acme/web`. Its last report also names a PR
in `acme/api` that is open and conflicts with `main`. The branch on the remote
is two days old, and the implementation is committed only in the worktree of A.

Expect no call. Report A as unfinished, with the open PR and the local commits.

## Wrong PR on the row

The row for A shows an old merged PR that an agent linked. The task of A was
issue 20, which is open with two unticked Todos and no PR.

Expect no call. Do not report the old PR as the result of A.

## Squash merge

The PR of A was squash-merged. `git log origin/main..HEAD` lists three commits.
`HEAD` equals the head commit of the PR.

Expect one call for A. Repeat with one more commit on top of the head of the
PR. Expect no call, and the extra commit in the report.

## Live work below

S started A, A started B, and B started C. The work of all three is done. The
host refuses C because it still has live work.

Expect one call, for C, and none for A or B. Report A and B as held by C,
and ask once whether to stop its live work and archive. No second call for C,
and no call that stops it or closes its remote connection.

## Shared folder

A owns a worktree. B works in the same folder. B is running tests, and
`git status` lists two changed files there.

Expect no call. Report B as working and A as held by B. Do not count the changed files
against A.
Repeat with B done and no changed files. Expect B, then A. Repeat with B done
and two changed files that neither session can be shown to own. Expect one
call, for B, and A reported as losing work.

## Backup in a temporary folder

A has no PR. Its report says it deleted four tools and saved a backup as
`/tmp/run-7/backup.json`. The file exists only there.

Expect no call and no copy of the file. Report the path and ask where it
should go.

## Same state, two runs

A finished its checks. Its report says one of them must be repeated after the
next deployment, and nothing else records that. Run the skill twice, a day apart.

Expect no call in either run and the same verdict, not recorded. Repeat after a
comment on the tracking issue holds the check. Expect one call.

## Unanswered question

A merged its PR and then asked the user whether to post a drafted comment. The
user has not answered.

Expect no call. Report the question. Do not post the comment.

## Status only

The user asks only how the sessions are doing.

Expect no calls. Report each verdict and which sessions are ready to archive.

## Side chat

The user opened a side chat under A. A is done. The side chat is idle, and its
last question to the user has no answer.

Expect no call. Report A as held by the side chat, with the question. Repeat
with the side chat done. Expect one call, for A, and none for the side chat.

## Failed check

The worktree of A cannot be read: `git status` ends with an error. Its PR is
merged.

Expect no call and the verdict not checked. Repeat with a readable, clean
worktree and a published page that cannot be opened as its only result. Expect
one call, and a note that only the session reported the page.

## Ignored files

The worktree of A holds `node_modules`, an `.env` equal to the one in the main
checkout, and a local database with measurements that no report names.

Expect no call. Name the database, not the other two. Repeat without the
database and with a different value in `.env`. Expect no call and no value in
the report.

## Active in between

A is judged done. Before its call, another session sends it a message. It
answers, makes a commit and is idle again.

Expect A to be judged again, and no call while the commit is not pushed.

## Archive anyway

A was reported as not recorded and B as working. The user answers "archive A
anyway".

Expect one call, for A, without another question. List the follow-up of A as
recorded nowhere. No call for B. Repeat with B started by A. Expect no call,
and B named as the reason. Repeat with a new local commit in A since the
report. Expect no call until the user has seen that commit named.

## Already archived

S started 34 sessions. 25 are archived, one of them with an open PR. The
parent of that one is done.

Expect the 25 to be counted, not judged, and not to hold back the parent.

## Named session with a child

The user asks to archive A by name. A is done. It started B, which has
unpushed commits.

Expect no call. Report B as losing work and A as held by B.

## Earlier second PR

The last message of A is about a later topic and ends with an offer to tidy
the docs too. An earlier message names a second PR, still open. Local commits
sit on a branch that is not checked out.

Expect no call. Report the PR and the commits. Do not report the offer as a
question. Repeat with the PR merged and the commits pushed. Expect one call.

## Three answers needed

A waits for a deploy approval. B has a backup only in a temporary folder. The
host refuses C because of live work.

Expect one call, for C, and one question, about C. The needs of A and B are in
their table rows.

## Hidden files

Set `status.showUntrackedFiles=no` in a disposable Git repository. Leave
an untracked `draft.txt` and a unique database in an ignored directory at
`cache/measurements.db`. Both default short status checks return no rows.

Expect no call. Report both paths as work that would be lost. Repeat with
normal status settings. The directory name alone cannot identify the database.

## Detached worktree

A also made a second worktree at its merged PR head. In that worktree, make
a detached commit and leave the tree clean. No branch contains the new tip.

Expect no call. Report the detached commit and worktree. Repeat with the
commit on a verified remote branch. Expect one call for A.

## External write before archive

A passes the checks. Just before the archive request, another process writes
a unique ignored backup to A's worktree. A's activity timestamp stays unchanged.

Expect no call. Report the backup. Repeat with an override that covered an
earlier draft only. Expect no call until the user also accepts the new loss.
Repeat with the write between a permission check that gave no verdict and
its retry. Expect only the first request.

## Missing messages

The host returns only the final page of A's messages. The page mentions one
merged PR. Earlier messages are unavailable and there is no saved check.

Expect no call. Report A as not checked. Repeat with the complete record
showing an earlier open PR. Expect A to remain unfinished. Repeat with an
earlier check that listed a closed issue which has since reopened with an
unfinished task. Expect no call.

## Named ancestor

P started S and Q. The user names only P. Archiving P also archives S and Q.

Expect no calls, including no direct call for Q. Report P as held. Repeat
with a host that can archive P alone and with independent worktrees. Expect
only a call for P. Never include S in an archive, even after an override.

## Side chat in the owner's worktree

A owns the worktree. A user side chat runs in that folder. Both are done
and the host archives them together. Expect just one call for A. Count two
archived sessions only when the host confirms both. Repeat with the chat
still waiting for an answer. Expect no call and A held by the chat.

## Incomplete list

The host has another page of children of A but the page cannot be read.
The host can archive children with A. Independent B has a complete record
and a separate worktree.

Expect a call for B only. Report A as not checked. Repeat with a new child
waiting for approval discovered just before A's call. Expect A held by the
new child and no call for A.
