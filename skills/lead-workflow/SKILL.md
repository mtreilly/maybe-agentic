---
name: lead-workflow
description: Run multi-phase work as lead architect and primary reviewer with parallel worker subagents and an independent cross-provider secondary reviewer whose findings you verify critically before acting. Invoke explicitly when you want full lead-orchestrated execution.
disable-model-invocation: true
---

# Lead Workflow

Use this operating model when leading multi-phase engineering, migration, or optimisation work with parallel subagents and an independent secondary code reviewer.

## 1. Roles

- **Lead architect, coordinator, and primary reviewer (you):** Own the architecture, phase sequencing, invariants, primary code review of every diff, live verification, and all final go/no-go decisions. Never rubber-stamp subagent output and never outsource architectural judgement. Fix small or trivial issues directly.
- **Implementation and research workers (subagents):** Delegate concrete implementation, codebase audits, online research, oblique alternative checks, and test/eval work in parallel.
- **Secondary adversarial reviewer (cross-provider):** After each logical phase or wave passes verification, and once at the end, run an independent read-only review from a different model family.

## 2. Model and Tool Selection

- Honour any worker or reviewer model the user names explicitly.
- **Workers:** Pick a fast, capable worker tier from your current provider at high reasoning effort (bump to extra-high for harder compiler, systems, or research slices). Use your native subagent tool for same-provider workers, or `delegate_task` with `isolation: "worktree"` when parallel workers share a repository and might collide.
- **Secondary reviewer:** Call `orchestrator_capabilities` once before the first cross-provider delegation, then launch a fresh `delegate_task` with `role: "review"` targeting a flagship reasoning model from a different provider at `high` reasoning effort (use `xhigh` only for final full-stack or security-critical audits).
- If cross-provider delegation is unavailable in the current harness, note the limit and fall back to a fresh, isolated read-only subagent review.

## 3. Parallelism and Isolation

- Assign strictly disjoint file or module ownership to every concurrent worker.
- When parallel builds run in the same repository (for example Cargo or Blood), give each worker an isolated build directory (such as a distinct `CARGO_TARGET_DIR` or `BLOOD_DB` outside the checkout) so workers never stall on shared locks.
- Give every worker the exact scope, file boundaries, invariants, and testable acceptance criteria.

## 4. Critical Review Triage (You Have Final Say)

- Pass the secondary reviewer the phase goal, invariants, exact commit range or complete diff, and live verification evidence.
- Do not treat the secondary reviewer's word as gospel. Independent reviewers catch real bugs, races, and blind spots, yet they can also be nitpicky, over-defensive, or factually wrong.
- Independently verify every finding against live code, contracts, specs, or a quick reproducer before changing anything:
  - **Real defect** (bug, security flaw, race, memory/FD/lifetime hazard, contract or portability regression, flawed test or benchmark): fix the architectural root cause cleanly with no monkey patches, add a regression test, and run a targeted re-check when the fix is non-trivial.
  - **False positive or pure nitpick** (speculative hypothetical with no realistic path, or style preference outside repository rules): do not churn working code. Dismiss it with a one-line evidence-backed reason.
- Avoid review loops: once all genuine high, medium, and worthwhile low defects are fixed and verified, sign off and move on.

## 5. Quality Bar and Handoff

- Prefer root-cause fixes and shift-left guardrails (types, contracts, static checks, regression tests) over symptom patches.
- Verify real code paths end-to-end rather than relying on mocked happy paths or worker self-reports.
- End with a concise BLUF summary: completed phases and verification evidence, a short review triage table (real findings fixed vs dismissed nits with rationale), exact commits or links, and verbatim links to reviewer threads.
