# Remy Skill Recipes

Engineering-grade skill recipes for working with LLMs.

This repository is a curated collection of reusable, structured prompt workflows
designed for software engineering tasks — code review, commits and pull requests,
documentation, research, and work split across several agent sessions.

Each skill follows the [SKILL.md open standard](https://agentskills.io/) —
compatible with Cursor, Claude Code, VS Code + Copilot, Codex, Gemini CLI, and other SKILL.md-compatible agents.

---

## Quick Start

### Browse

#### Review and merge

Check a change, review pull requests and merge them.

| Skill | Type | Description |
|---|---|---|
| [change-reaudit](skills/change-reaudit/) | Execution | Re-audit code changes for side effects, regressions, and edge cases |
| [pr-review-ste](skills/pr-review-ste/) | Execution | Review PRs at a chosen level and post P0–P3 findings as STE-style comments in the repository's language (Korean or English), with optional fixes |
| [pr-review-merge](skills/pr-review-merge/) | Execution | Review PRs in order with pr-review-ste --fix and merge each once only P3 findings remain and CI passes |
| [gh-ship-pr](skills/gh-ship-pr/) | Execution | Push a committed branch, register a ready PR, optionally wait for CI, address review comments, and merge |

#### Commit preparation

Confirm the branch and clean up before committing.

| Skill | Type | Description |
|---|---|---|
| [branch-context-check](skills/branch-context-check/) | Execution | Verify branch/worktree intent before staging, committing, or pushing |
| [finalize-and-commit](skills/finalize-and-commit/) | Execution | Finalize code for production — dedup, hardcode audit, clean commits |
| [docs-finalize-and-commit](skills/docs-finalize-and-commit/) | Execution | Finalize documentation with convention discovery and consistency checks |

#### Agent sessions

Split work across sessions, hand it to another machine, and archive the sessions that are done.

| Skill | Type | Description |
|---|---|---|
| [parallel-sessions](skills/parallel-sessions/) | Execution | Re-check the remaining work, group it so no two sessions write the same files, and start the independent parts in new sessions at once |
| [archive-done-sessions](skills/archive-done-sessions/) | Execution | Check the sessions this one started, archive those whose work is finished and recorded, and report what the rest still need |
| [remote-handoff](skills/remote-handoff/) | Execution | Write a self-contained brief for an agent on another machine or account, plus the checklist to verify its work here after the merge |

#### Documentation

Write architecture documents, record decisions and format Notion pages.

| Skill | Type | Description |
|---|---|---|
| [architecture-spec](skills/architecture-spec/) | Execution | Risk-based architecture doc generation with auto-leveling (A/B/C) |
| [frontend-decision-sync](skills/frontend-decision-sync/) | Execution | Persist reusable frontend decisions into project documentation |
| [notion-format](skills/notion-format/) | Execution | Auto-detect content type and format rich Notion documents |

#### Research

Compare how products and open-source projects solve the same problem.

| Skill | Type | Description |
|---|---|---|
| [competitive-feature-benchmark](skills/competitive-feature-benchmark/) | Execution | Compare competing products at the UX and interaction level |
| [oss-code-analysis](skills/oss-code-analysis/) | Execution | Analyze OSS repos at the code level (compare or deep-dive mode) |

#### UI and UX

Fix CJK text wrapping and keep track of recurring UX concepts.

| Skill | Type | Description |
|---|---|---|
| [cjk-text-wrap-audit](skills/cjk-text-wrap-audit/) | Execution | Diagnose CJK text-wrapping bugs with evidence-first cascade and verification checks |
| [ux-sentinel](skills/ux-sentinel/) | System | Auto-detect recurring UX concepts and persist to Notion DB |

### Install a skill

Install all skills at once from the [skills.sh marketplace](https://skills.sh/comsky/remy-skill-recipes):

```bash
npx skills add comsky/remy-skill-recipes
```

Install one skill:

```bash
npx skills add comsky/remy-skill-recipes --skill parallel-sessions
```

Or copy a single skill manually:

```bash
# Cursor
cp -r skills/change-reaudit ~/.cursor/skills/

# Claude Code
cp -r skills/change-reaudit ~/.claude/skills/

# VS Code + Copilot (auto-discovers .claude/skills/ or use dedicated path)
cp -r skills/change-reaudit ~/.copilot/skills/
```

The agent will automatically discover and activate the skill when a matching task appears.

### Use directly

1. Identify whether your task needs:
   - An **Execution Skill** (single-run workflow), or
   - A **System Skill** (persistent / automation behavior).
2. Read the **Inputs Required** section carefully.
3. Provide complete context.
4. Validate output using the skill's checklist.

Most bad outputs come from incomplete inputs.

---

## Skill Format

Every skill is a folder containing a `SKILL.md` file with YAML frontmatter:

```yaml
---
name: change-reaudit
description: >
  Re-audit code changes to identify side effects, regression risks,
  and unhandled edge cases before merging or deploying.
license: MIT
metadata:
  compatibility: Claude Code, Cursor
  type: execution
  category: review
  maturity: stable
  estimated_time: 10 min
---
```

Agents read only `name` and `description` during discovery (~100 tokens).
The full markdown body loads only on activation.

---

## Skill Types

### 1. Execution Skills

Single-run structured workflows.

Used for:

- Code review
- Change auditing
- Competitive benchmarking
- Documentation writing
- Refactoring validation

These skills:

- Require explicit inputs
- Produce structured outputs
- Contain guardrails and failure patterns
- Include realistic examples

---

### 2. System Skills

Persistent or automation-oriented behaviors.

Used for:

- Continuous concept detection
- Knowledge tracking
- External DB synchronization
- Conversation-wide logic

These skills:

- Define activation rules
- Maintain state (conversation or external DB)
- Specify side effects explicitly
- Include operational guardrails

---

## Skill Categories

| Category      | Description                        |
| ------------- | ---------------------------------- |
| review        | Change audits, pull request review and merge |
| research      | Product and open-source comparison |
| cleanup       | Branch checks and commit structuring |
| documentation | Architecture specs, decisions, formatted docs |
| automation    | Agent sessions, publishing, DB-connected skills |

---

## Skill Structure

### Execution Skill Structure

- Purpose
- When to Use
- When NOT to Use
- Inputs Required
- Output Format
- Procedure
- Guardrails
- Failure Patterns
- Examples (minimum 2)

---

### System Skill Structure

- Purpose
- Scope (triggers / non-triggers)
- Inputs / Signals
- Core Behavior (Detection → Decision → Action)
- Output / Side Effects
- Guardrails
- Failure Patterns
- Examples

---

## Skill Maturity Levels

- Draft — experimental
- Stable — reliable for repeated use
- Production — validated in real workflows

---

## Model Assumptions

Skills are model-agnostic.

Assume:

- A reasoning-capable LLM
- Structured context input
- Long-context support preferred

---

## Philosophy

LLMs are unreliable without structure.

Structure reduces:

- Hallucination
- Ambiguity
- Context loss
- Overconfidence errors

Prompting is engineering.

System skills extend this philosophy
into persistent decision-memory patterns.

---

## Contribution

This repository is primarily maintained for personal reuse,
but high-quality pull requests are welcome.

Rules:

- Use the correct template (`_template/execution-template.md` or `_template/system-template.md`)
- Follow the SKILL.md standard (YAML frontmatter required)
- Include realistic examples
- Document guardrails and failure patterns
- Add the skill to both READMEs and to its group in `skills.sh.json`

---

## License

MIT
