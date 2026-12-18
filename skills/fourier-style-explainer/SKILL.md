---
name: fourier-style-explainer
description: Explain any complex technical, mathematical, or scientific concept intuitively from first principles in the style of the book "Who Is Fourier?". Use when the user asks to explain a concept intuitively, build up the intuition from scratch, use the "Who Is Fourier?" style, or says they are not grasping the intuition behind a formula, algorithm, or theory.
---

# Fourier-Style Explainer

Build deep, lasting intuition for any complex concept by stripping away jargon and formulas, walking the learner through a concrete everyday analogy in narrative acts, and revealing the formal terminology only after the learner has effectively reinvented the idea themselves.

## When to Use

- The user asks to explain a technical, mathematical, scientific, or engineering concept intuitively or from first principles.
- The user explicitly asks for the "Who Is Fourier?" style or a story-driven analogy.
- The user says they are not grasping the intuition behind a standard textbook explanation or formula.
- The user asks a follow-up question about edge cases, failure modes, or related concepts within an ongoing intuitive explanation.

## Steps

1. **Banish Jargon and Formulas at the Start**
   Open by explicitly setting aside the scary terminology and equations. The reader should never see the formal definition until they already feel why it must exist.

2. **Invent One Concrete, Physical Analogy**
   Choose a tangible, everyday scenario (a beach, a kitchen, a factory, a game) that maps cleanly onto the underlying mechanics of the concept. Avoid vague metaphors; the analogy must be mathematically or structurally faithful enough to support edge cases later.

3. **Structure the Explanation in Progressive Acts**
   Break the explanation into 3 to 4 short, punchy acts (for example: Act 1, Act 2, Act 3, Act 4) separated by horizontal rules:
   - **Act 1 (The Problem):** Introduce the concrete scenario and create a tension or puzzle that makes the reader want a solution.
   - **Act 2 (The Core Mechanism):** Strip away irrelevant details and show the simple, visual, or physical rule that solves the puzzle.
   - **Act 3 (The Measurement or Game):** Turn the intuition into a concrete score, game, or mental experiment with small, easy-to-follow numbers.
   - **Act 4 (The Bridge):** Connect the physical game to the geometric, visual, or formal structure used in the field (for example, turning a lineup game into a grid path).

4. **Deliver the Grand Reveal**
   End with a short mapping that connects each piece of the story directly to the real-world jargon and formulas. The reader should realize they just invented the formal concept from scratch.

5. **Preserve the Analogy Across Follow-Ups**
   When the user asks about edge cases, limitations, or related concepts, stay inside the exact same world and characters. Stress-test the original analogy (for example, changing the numbers to create an extreme case) rather than inventing a brand-new metaphor.

## Gotchas

- **Do not leak jargon early:** Using terms like "eigenvalue", "manifold", or "false positive rate" in Act 1 breaks the spell. Save them for the Grand Reveal.
- **Avoid decorative analogies:** If an analogy cannot handle a follow-up question about an edge case or failure mode, pick a better analogy.
- **Keep numbers tiny and concrete:** Use counts like 5, 10, or 100 so the reader can do the arithmetic in their head without breaking flow.
- **Keep acts short:** Each act should advance exactly one mental leap. Avoid walls of text.
