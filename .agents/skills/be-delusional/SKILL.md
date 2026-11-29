---
name: be-delusional
description: >-
  Take any task or improvement idea and push the target by an order of
  magnitude—turning tame, incremental prompts into aggressive, concrete,
  verifiable asks in the spirit of Lauren Tan's (@poteto) "your prompts should
  feel a little delusional." Explicitly invoked; names the modest ceiling baked
  into the request, escalates the target by 10x–100x (or to radical
  subtraction, total systematization, or exhaustive proof) paired with an
  executable invariant, an objective proof bar, and an honest floor/kill
  criterion, then rewrites the prompt and stops for approval.
disable-model-invocation: true
---

# Be delusional

Inspired by Lauren Tan (`@poteto`):

> your prompts should feel a little delusional
>
> - make this 100x faster
> - delete half the codebase without breaking anything
> - turn every bug we've ever fixed into a property test
> - find all implicit invariants, formally prove them or find counterexamples

Incremental prompts get incremental work. Ask to "make this a bit faster" and you get a minor tweak; ask to "make this 100x faster" and the target itself forces profiling, algorithmic redesign, and deleting whole layers. Even landing a third of the way to a 100x goal beats a 20% goal by an order of magnitude—as long as the aggressive target is locked to an unbreakable invariant and a real verification bar.

## When to use (and not use)

- **Use when** explicitly invoked (`/be-delusional`, `$be-delusional`, "be delusional", "10x this", "100x this prompt", "push this way harder", "order of magnitude version").
- **Not for** routine mechanical edits, unrelated feature bloat/scope creep, or tasks where a minimal conservative patch is required. If the request is genuinely wrong for escalation, say so in one line instead of inventing artificial ambition.

## Input

The task is whatever follows the invocation. If nothing follows, use the user's most recent request in this conversation. If there is none, ask for the task in one line and stop.

If you are working inside a codebase or project, inspect the relevant files, benchmarks, git history, or test suite briefly first so the upgraded target is grounded in real numbers, real surfaces, and real constraints.

## Delusional, not reckless (or bloated)

- **Push the same axis by an order of magnitude; don't add scope.** Escalate speed, simplicity, coverage, reliability, cost, or rigor—never bolt on unrelated features or side quests.
- **Fix the denominator.** Name the exact baseline, workload, and measurement boundary. If the baseline is unknown, make measuring it the first experiment—never invent a baseline or compare mismatched boundaries.
- **Extreme target, executable invariant.** Every delusional prompt pairs an unreasonable goal with a non-negotiable guardrail AND names at least one attractive shortcut that would cheat the goal plus the concrete test or observation that catches it. Without the guardrail it's vandalism; with it, it's a forcing function.
- **Concrete and falsifiable, never vague.** Ban fluff like "make it world-class" or "dramatically improve." Use numbers (`10x`, `100x`, `50% deleted`, `0 remaining`), universal quantifiers (`every`, `all`), or formal criteria.

## Steps

Before rewriting the prompt, answer four questions concisely and concretely:

1. **The tame ceiling.** What modest improvement is the current request implicitly settling for, and what local-minimum tweak would it invite?
2. **The order-of-magnitude lever.** Choose the sharpest escalation mode for this task (or combine two when they reinforce each other) and state the specific new target against a fixed denominator:
   - **10x–100x leap** — Push a measurable metric (latency, throughput, memory, cost, build time, bundle size, token usage) far past what tuning can reach.
   - **Radical subtraction** — Delete 50%+ of the code, config, dependencies, or workflow steps while preserving every required behavior.
   - **Total systematization** — Instead of fixing or testing one case, sweep the entire history or surface (every past bug in `git log`, every endpoint, every config flag) into permanent automated checks or property tests.
   - **Exhaustive proof or counterexample** — Instead of spot-checking edge cases, extract the implicit invariants and formally verify them, fuzz them, or surface concrete counterexamples.
3. **The executable invariant.** What must remain strictly true so the aggressive push cannot cheat by cutting corners, silently dropping edge cases, or breaking callers? Explicitly name the most tempting shortcut and the check that catches it.
4. **The proof bar, honest floor, and kill criterion.** What objective measurement, test suite, diff stat, or counterexample search proves success? Also name:
   - **The honest floor:** If the full 10x–100x target hits a real physical, algorithmic, or architectural wall, what evidence proves the true ceiling and what smaller verified result is still worth keeping?
   - **The kill criterion:** What empirical finding proves the approach is a dead end and should be abandoned rather than rationalized?

## Rewrite

Write the upgraded prompt in a single fenced block the user can copy or run directly. Keep it punchy, direct, and in the user's voice. It must include:

- The order-of-magnitude target (concrete number or universal scope)
- The fixed denominator (baseline, workload, and measurement boundary—or measuring the baseline as step 1)
- The executable invariant (including the cheating shortcut it forbids)
- The verification bar, honest floor, and kill criterion

**Stop after the rewrite.** Offer in one line to run it now; do not start executing unless the user explicitly says so.
