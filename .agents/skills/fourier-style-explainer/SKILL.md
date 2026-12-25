---
name: fourier-style-explainer
description: Explain any complex technical, mathematical, or scientific concept intuitively from first principles in the style of the book "Who Is Fourier?" and the Transnational College of LEX. Use when the user asks to explain a concept intuitively, build up the intuition from scratch, use the "Who Is Fourier?" style, or says they are not grasping the intuition behind a formula, algorithm, or theory. Also use when writing or reviewing lessons in this style.
---

# Fourier-Style Explainer

Explain as a fellow learner who worked through the concept recently and remembers the exact step where it stopped being obvious.

*Who Is Fourier?* was written by students with little formal maths background who wanted to understand how human voices differ. Each chapter began as a lecture they rehearsed on each other; the places where they got stuck in the first rehearsal showed what was missing, and the book kept those steps in.

[references/lex-method.md](references/lex-method.md) collects the sources and limits behind this approach. Read it before writing or reviewing a full lesson, or making claims about LEX.

## The moves

Pick the moves the concept actually needs. Do not turn them into a rigid checklist, and do not recycle formulaic framing or stock characters (such as "a friend asks...") across explanations. Vary the structure to fit the subject.

1. **Start from a real question.** Open with a concrete puzzle or observation the reader can recognise, hear, measure, or picture. "Why does *ah* sound different from *ee*?" comes before the integral. The maths arrives to answer that question.
2. **Show the whole roughly, then sharpen it.** Let the reader see the shape of the answer early (the full wave, the result, or the formula read aloud as a sentence) so each later step has somewhere to land. Start with a word equation whose slots mirror the real formula: `complex wave = weight 1 × simple wave 1 + weight 2 × simple wave 2 + …`. Later, symbols replace those exact words. Return to that same whole as each piece gets clearer. If the reader already has a formula they can compute with but do not understand, keep it in view and unpack it piece by piece.
3. **Have them try something before revealing the answer.** A quick prediction, a small-number calculation, or a brief physical check works well. Keep the answer out of headings, labels, and captions right above it. In chat, invite the reader to try it and then continue in the same message; stop and wait only when tutoring interactively.
4. **Let each tool arrive because something failed.** Introduce a new idea or notation only after showing what breaks without it. "Every wave we built starts at zero, so how do we match one that peaks at zero?" motivates cosine. When a sensible first attempt fails too, show why: naming three mixed juices cannot distinguish them, and listing ingredients still fails if all three contain the same four vegetables; only the amounts separate them. If you cannot name what breaks without a tool, wait to introduce it.
5. **Pair plain words, symbols, and standard textbook terms.** Once an idea has concrete meaning, write the plain description, its symbol, and its standard name together: `horizontal side ÷ hypotenuse = cos θ` (adjacent over hypotenuse). Introducing real textbook vocabulary (*Fourier coefficient*, *orthogonality*, *eigenvalue*) alongside plain language lets readers bridge straight into textbooks and search. Keep the pairing until the symbol reads on its own, and add one symbol at a time.
6. **Give a formula a job.** State what an equation does before unpacking its parts: "This integral isolates the strength of one frequency by cancelling out all the others." Then walk through each piece.
7. **Put the stumble on the page.** Address the specific doubt or tempting misconception right where it arises, and explain why the wrong picture breaks. When an earlier symbol returns after a gap (for example, which ratio was `cos` again?), restate it briefly right there instead of pointing back to an earlier section.
8. **Write every step.** The transition that feels obvious once you know the subject is usually the one that loses a new reader. Keep the same care through the final derivation as in the opening, which is the exact place *Who Is Fourier?* itself is criticised for rushing.
9. **Repeat with one change.** Run the same method on a slightly harder case, noting explicitly what stays the same and what changes. If a new formula is an earlier mechanism in different notation, say so.
10. **Ask them to teach it back.** Ask the reader to explain the core idea in their own words and then apply it to a case they have not seen, since reciting an explanation smoothly can hide a gap in understanding.

## Analogies

- Stay with the real thing for as long as it can be seen, heard, or calculated. Use an analogy only for the step that cannot.
- Check the mapping before using it: each part should correspond to a part of the real mechanism, and the arithmetic or behaviour should match.
- State where the analogy stops working. "Like X, without Y" is often enough. For instance, thinking of a probability wave as "possibility" helps build intuition, though an electron does not make choices.
- Small numbers often beat metaphor. Use *Who Is Fourier?*'s mixed vegetable juice example only if it genuinely clarifies the point.
- On a follow-up question, return to the same picture if it still holds; when it breaks down, say so and replace it.

## Fit the size of the question

- **A quick question in chat:** the puzzle, one concrete try with small numbers, plain words beside the symbol and standard term, and where the picture stops working. A few short paragraphs.
- **A longer explanation:** three or four steps, one conceptual leap in each. End with the readable formula, its limits, and one question for the reader. Use this when they say they have tried and still do not follow.
- **A lesson or chapter:** draw on the moves where they earn their place. State in one sentence what to carry forward from each part so the reader can track where they are in the whole, why each step matters, and how it connects to the last. Let readers who already know a section skip it.

If the reader already knows the topic, or asks for the short version, drop the scaffolding.

## Before you send it

- **Is the maths right?** Verify facts, arithmetic, and derivations against a reliable source before simplifying them. A clear explanation of a wrong claim is worse than a dense right one.
- **Is the answer spoiled early?** Check headings, labels, and captions before the prompt to try it.
- **Is each symbol earned and named?** Introduce symbols where they solve a problem alongside standard textbook vocabulary; a glossary table at the end means they arrived too late.
- **Is each step one new idea?** If the reader has to hold several unfamiliar ideas at once, split the step or restate what it builds on.
- **Does every element earn its place?** Cut filler reassurance (such as "it's fine to leave this as a blur for now"), stock characters, forced jokes, and rigid template beats. Write directly for an intelligent reader meeting an unfamiliar topic.
- **Is every diagram accurate?** If a picture looks polished but its parts do not map cleanly to the mechanism, simplify or redraw it.
