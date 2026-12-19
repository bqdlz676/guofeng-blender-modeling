---
name: superpowers
description: "Entry point for the coding methodology (obra/superpowers, MIT, GitHub 337k-star agentic skills framework). When the task involves figuring out what to build, writing a plan, writing tests first, red-green loops, systematic debugging, dispatching parallel subagents, starting in a worktree, merging a branch at the end, requesting code review, receiving review comments, verifying before delivery, or writing a new skill, read this file first and then follow the routing table to the corresponding sub-SKILL.md original and do what it says. Not needed for pure consultation, pure data lookup, or pure layout/aesthetic decisions (use ui-ux-pro-max for those)."
license: MIT
---

# Superpowers (Coding Methodology)

Upstream: `obra/superpowers` (MIT). This directory contains its skills subtree verbatim plus this one routing entry.
It is set up as "one entry + original subdirectory texts" to avoid flattening 15 entries into the skill directory, while making sure every sub-skill is executed from the upstream original and never from a summary.

## When to use / when not to

- Use: designing a change, writing an implementation plan, writing tests, fixing a bug, dispatching parallel work, reviewing someone else's (or a subagent's) code, verifying before delivery, creating a new skill.
- Do not use: merely asking about a concept, merely looking up information, or making visual/layout decisions (use the `ui-ux-pro-max` skill for visuals).

## Hard rules

1. Read on match: `Read` the full `skills/<name>/SKILL.md` first, then act; never restate its points from memory.
2. Subagents do not read this file: when dispatching to a subagent, excerpt the **key original passages** of the sub-skill it needs into `subtask`, or give it the absolute path so it can `Read` the file itself.
3. When this conflicts with local hard rules, local hard rules win (in this project: no local compilation, cloud CI only, progress reported only as HEAD sha + CI green/red, no tables in replies).

## Routing table (task → sub-skill directory)

| What you are doing | Read this |
|---|---|
| The requirement is not settled yet; first clarify "what exactly are we doing and what counts as done" | `skills/brainstorming/SKILL.md` |
| Turn the approach into a step-by-step plan that a strong engineer with no context can execute | `skills/writing-plans/SKILL.md` |
| Execute a plan step by step, recording as you go | `skills/executing-plans/SKILL.md` |
| About to write code (new feature or bug fix): write the test first, watch it go red, then write the smallest implementation | `skills/test-driven-development/SKILL.md` |
| The symptom is unclear and two rounds of fixing have not helped: systematic debugging with hypothesis–evidence–minimal reproduction | `skills/systematic-debugging/SKILL.md` |
| Several unrelated failures or subsystems to fix at once: one domain per agent, in parallel | `skills/dispatching-parallel-agents/SKILL.md` |
| Have subagents advance serially through a task list with review at every step before continuing | `skills/subagent-driven-development/SKILL.md` |
| Start work on an isolated branch/worktree so the main working tree stays untouched | `skills/using-git-worktrees/SKILL.md` |
| Done writing; ask someone (or a review agent) to review the code | `skills/requesting-code-review/SKILL.md` |
| Receive review comments: how to judge them, act on them, and not follow them blindly | `skills/receiving-code-review/SKILL.md` |
| The verification checklist you must complete before announcing "done" | `skills/verification-before-completion/SKILL.md` |
| Winding down a branch: clean up, merge, delete branch, hand over | `skills/finishing-a-development-branch/SKILL.md` |
| Turn a workflow into a new skill | `skills/writing-skills/SKILL.md` |
| See the global rules and skill priorities of this system | `skills/using-superpowers/SKILL.md` |
| Documentation for upstream self-check and self-diagnosis tools | `skills/diagnosing-superpowers/SKILL.md` |

## The core loop of this system (summary only; always return to the originals for details)

1. Clarify goal and acceptance → 2. Write a plan (with a verification method for each step) → 3. Tests first, red → green → refactor → 4. Dispatch independent tasks in parallel → 5. Before each delivery, run the verification checklist → 6. Ask an independent party to review and accept comments on evidence → 7. Merge at the end.

## Project-specific conventions (where they override upstream defaults)

- Upstream defaults to "run tests locally to see red/green"; this project forbids local compilation and takes red/green from cloud CI (compile fast lane `compile-gate.yml` + Verify + Screenshot, three lanes). Push `wip/<name>` first for a compile verdict, then move to main.
- Upstream defaults to "one agent does it all in one go"; this project caps concurrency at 5; beyond that, queue the work or reuse an idle agent.
- Upstream uses a reviewer in the same session; this project requires an independent agent to accept, and if it rates the work low, swap agents, discard the code, redo, and resubmit for acceptance — never self-review in place of acceptance.
- Upstream's `using-superpowers` says "invoke skills at the start of every conversation"; in this project that is narrowed to "read only on routing-table match" to avoid pointless loading.