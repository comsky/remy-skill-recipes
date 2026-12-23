# Parallel Sessions regression cases

Run these cases with a simulated host. Record each attempted launch with its
repository and base. Compare the attempts and the final report with the expected
results below. Each case starts with an empty launch log and no running sessions
unless the case says otherwise. Use independent files and the default branch
unless the case names a conflict. Do not start real sessions.

## User limit

The user permits two sessions. The host accepts five. Three ready groups have
the launch order A, B, C. The host accepts A and B.

Expect exactly two calls, for A and B. Report two starts. List C under
**Not started** with the user limit and the need for another go-ahead.
Repeat with a limit of zero. Expect no calls and all three groups listed.

## Existing owners

A running session edits the access check in `src/access.py` for issue 10 and
holds the only test database. The user asks for issues 11, 12 and 13.
Issue 11 changes the same check. Issue 12 recreates the database.
Issue 13 only updates a help page.

Expect one call for issue 13. Report 11 and 12 separately with the owner
and the release each needs. Assign neither item to the running session.

## Lost response

The user permits one session. The host loses the response for A before B
starts. The running list is empty. History shows A started and finished.

Expect one total call for A across both attempts to plan the work. Count A
once and hold B. Repeat with history unavailable. Expect the same calls,
zero confirmed starts and an explicit unknown status for A. Do not retry A
or spend its reserved slot on B.

## Fallback checkout

A requires `acme/api` at commit `abc1234` on `feature/api`. The current
checkout is `acme/web`. The host refuses A over its limit. Its cards always
start on the current repository's default branch.

Expect no card and zero starts. Report the required repository and base.
Repeat without a launch tool. Expect a manual brief naming the repository,
branch and commit, with instructions to verify the base before editing.
