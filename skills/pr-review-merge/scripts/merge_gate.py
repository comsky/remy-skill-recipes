#!/usr/bin/env python3
"""Hold a pr-review-merge run open until its PRs are merged (see SKILL.md).

Subcommands:

  init --repo OWNER/REPO --prs N [N ...] [--exempt CHECK ...] [--no-wait-ci]
      Record the run for this session (CLAUDE_CODE_SESSION_ID). With
      --no-wait-ci a pending check does not hold a PR; a failed one still does.
  stop --reason TEXT
      Record that the run stopped for the user; the gate lets the session stop.
  status
      Print each PR's state and what still holds it. In a --no-wait-ci run,
      also print how the checks of each merged PR stand now.
  hook
      Stop-hook mode: read the hook JSON on stdin. While a PR of the run is
      neither merged nor skipped, block the stop with what is left.

The gate reads GitHub, not the conversation: PR state, unresolved review
threads and required checks. A session with no run, or a run that is done or
stopped, is never blocked, so the hook does nothing outside this skill.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

STATE_DIR = Path.home() / ".claude" / "pr-review-merge"
# The host stops honoring repeated blocks on its own; this cap ends a run that
# cannot progress (e.g. a check that never finishes) with a clear reason. The
# count restarts whenever another PR merges, so it counts blocks without progress.
MAX_BLOCKS = 30
# Finished runs leave their state file behind; init removes ones older than this.
STALE_SECONDS = 7 * 24 * 3600


def state_path(session_id: str) -> Path:
    return STATE_DIR / f"{session_id}.json"


def load(session_id: str) -> dict | None:
    p = state_path(session_id)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def save(session_id: str, state: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state_path(session_id).write_text(json.dumps(state, indent=2), encoding="utf-8")


def gh_json(*args: str) -> dict | list:
    out = subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def gh_checks(*args: str) -> list | None:
    """`gh pr checks` exits 1 when a check fails and 8 while one is pending; its JSON is still valid."""
    proc = subprocess.run(["gh", "pr", "checks", *args], capture_output=True, text=True)
    if proc.returncode not in (0, 1, 8) or not proc.stdout.strip():
        return None
    return json.loads(proc.stdout)


def unresolved_threads(repo: str, number: int) -> int:
    owner, name = repo.split("/", 1)
    query = (
        "query($o:String!,$n:String!,$p:Int!){repository(owner:$o,name:$n){pullRequest(number:$p)"
        "{reviewThreads(first:100){nodes{isResolved}}}}}"
    )
    data = gh_json("api", "graphql", "-f", f"query={query}", "-f", f"o={owner}", "-f", f"n={name}",
                   "-F", f"p={number}")
    nodes = data["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]
    return sum(1 for t in nodes if not t["isResolved"])


def is_exempt(name: str, exempt: set[str]) -> bool:
    """The user names a check by its start ("SonarCloud"); match that prefix, ignoring case.

    A prefix, not a substring: "test" must not exempt "unit-test" and "e2e-test".
    """
    return any(name.lower().startswith(e.strip().lower()) for e in exempt if e.strip())


def split_checks(checks: list, exempt: set[str]) -> tuple[list[str], list[str]]:
    """Names of the failing and the pending checks, minus the exempt ones."""
    failing = [c["name"] for c in checks if c["bucket"] in ("fail", "cancel") and not is_exempt(c["name"], exempt)]
    pending = [c["name"] for c in checks if c["bucket"] == "pending" and not is_exempt(c["name"], exempt)]
    return failing, pending


def check_problems(
    repo: str, number: int, exempt: set[str], no_wait_ci: bool = False
) -> tuple[list[str], list[str]]:
    """Check required jobs by default. Without waiting, every reported failure counts."""
    checks = None
    if not no_wait_ci:
        checks = gh_checks(str(number), "--repo", repo, "--required", "--json", "name,bucket")
    if checks is None:
        checks = gh_checks(str(number), "--repo", repo, "--json", "name,bucket") or []
    return split_checks(checks, exempt)


def merged_checks(repo: str, number: int, exempt: set[str]) -> str:
    """How all checks of a PR merged without waiting stand now, required or not."""
    checks = gh_checks(str(number), "--repo", repo, "--json", "name,bucket")
    if not checks:
        return "no check result yet"  # not a pass: the runs may not have started, or gh failed
    failing, pending = split_checks(checks, exempt)
    parts = []
    if failing:
        parts.append("failing checks: " + ", ".join(failing))
    if pending:
        parts.append("pending checks: " + ", ".join(pending))
    counted = [c for c in checks if not is_exempt(c["name"], exempt)]
    if not parts and any(c["bucket"] == "pass" for c in counted):
        parts.append("checks passed")
    skipped = [c["name"] for c in counted if c["bucket"] == "skipping"]
    if skipped:
        parts.append("skipped checks: " + ", ".join(skipped))
    ignored = [f"{c['name']} ({c['bucket']})" for c in checks if is_exempt(c["name"], exempt)]
    if ignored:
        parts.append("exempt checks: " + ", ".join(ignored))
    return "; ".join(parts) or "no check result yet"


def pr_status(repo: str, number: int, exempt: set[str], no_wait_ci: bool = False) -> tuple[str, str]:
    """('merged' | 'skipped' | 'open', what holds it)."""
    pr = gh_json("pr", "view", str(number), "--repo", repo, "--json", "state,isDraft,mergeable")
    if pr["state"] == "MERGED":
        return "merged", ""
    if pr["state"] == "CLOSED" or pr["isDraft"]:
        return "skipped", "draft" if pr["isDraft"] else "closed"
    holds = []
    if pr.get("mergeable") == "CONFLICTING":
        holds.append("merge conflicts with the base branch")
    threads = unresolved_threads(repo, number)
    if threads:
        holds.append(f"{threads} unresolved review thread(s)")
    failing, pending = check_problems(repo, number, exempt, no_wait_ci)
    if failing:
        holds.append("failing checks: " + ", ".join(failing))
    if pending and not no_wait_ci:
        holds.append("pending checks: " + ", ".join(pending))
    holds.append("not merged")
    return "open", "; ".join(holds)


def evaluate(state: dict) -> list[tuple[int, str, str]]:
    exempt = set(state.get("exempt", []))
    no_wait_ci = state.get("no_wait_ci", False)
    return [(n, *pr_status(state["repo"], n, exempt, no_wait_ci)) for n in state["prs"]]


def cmd_init(args: argparse.Namespace) -> None:
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not sid:
        sys.exit("CLAUDE_CODE_SESSION_ID is not set; run this from the session's shell")
    if STATE_DIR.exists():
        for old in STATE_DIR.glob("*.json"):
            if time.time() - old.stat().st_mtime > STALE_SECONDS:
                old.unlink(missing_ok=True)
    save(sid, {"repo": args.repo, "prs": args.prs, "exempt": args.exempt,
               "no_wait_ci": args.no_wait_ci, "status": "running", "blocks": 0, "started": int(time.time())})
    print(f"gate set for {args.repo} " + " ".join(f"#{n}" for n in args.prs))


def cmd_stop(args: argparse.Namespace) -> None:
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    state = load(sid) if sid else None
    if not state:
        sys.exit("no pr-review-merge run in this session")
    state.update(status="stopped", reason=args.reason)
    save(sid, state)
    print("gate released: " + args.reason)


def cmd_status(_: argparse.Namespace) -> None:
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    state = load(sid) if sid else None
    if not state:
        sys.exit("no pr-review-merge run in this session")
    print(f"{state['repo']} status={state['status']}")
    for n, st, why in evaluate(state):
        if st == "merged" and state.get("no_wait_ci"):
            why = merged_checks(state["repo"], n, set(state.get("exempt", [])))
        print(f"#{n} {st}" + (f" — {why}" if why else ""))


def cmd_hook(_: argparse.Namespace) -> None:
    hook = json.load(sys.stdin)
    sid = hook.get("session_id", "")
    state = load(sid)
    if not state or state["status"] != "running":
        return
    if hook.get("background_tasks"):
        return  # a background wait (CI watch) resumes the session when it ends
    try:
        results = evaluate(state)
    except (subprocess.CalledProcessError, KeyError, json.JSONDecodeError) as exc:
        print(f"pr-review-merge gate could not read GitHub: {exc}", file=sys.stderr)
        return  # never trap the session on a gate error
    left = [(n, why) for n, st, why in results if st == "open"]
    merged = sum(1 for _, st, _ in results if st == "merged")
    if merged > state.get("merged", 0):
        state.update(merged=merged, blocks=0)
    if not left:
        state["status"] = "done"
        save(sid, state)
        return
    state["blocks"] = state.get("blocks", 0) + 1
    if state["blocks"] > MAX_BLOCKS:
        state.update(status="stopped", reason=f"gate blocked {MAX_BLOCKS} times without finishing")
        save(sid, state)
        return
    save(sid, state)
    n, why = left[0]
    rest = ", ".join(f"#{m}" for m, _ in left[1:])
    reason = (
        f"pr-review-merge is not done. #{n}: {why}."
        + (f" Still open after it: {rest}." if rest else "")
        + " Continue the skill's procedure for this PR. If the user must decide something, run "
        "`merge_gate.py stop --reason \"...\"` and then report."
    )
    print(json.dumps({"decision": "block", "reason": reason}))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--repo", required=True)
    p.add_argument("--prs", type=int, nargs="+", required=True)
    p.add_argument("--exempt", nargs="*", default=[])
    p.add_argument("--no-wait-ci", action="store_true")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("stop")
    p.add_argument("--reason", required=True)
    p.set_defaults(fn=cmd_stop)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    sub.add_parser("hook").set_defaults(fn=cmd_hook)
    args = parser.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
