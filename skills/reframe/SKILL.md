---
name: reframe
description: Teach the expert terms for what the user is building, borrow terms from neighbouring fields that solved the same shape of problem, then rewrite the user's description with them. Explicitly invoked with /reframe or $reframe.
disable-model-invocation: true
---

# Reframe

Teach the user the expert words for what they are building, so they can search for prior art and ask an agent for the right thing.

## Input

The subject is whatever follows the invocation. If nothing follows, use what the user is building in this conversation. If that is unclear, ask for it in one line and stop.

Start from the user's own files, code and description, not from a summary of them. Read the relevant sources first, and quote the user's wording when you map a term to it.

## Disambiguate first

If the description could name more than one problem, list the two or three problems it could be. Give each one the single term that names it and the sign that would tell it apart from the others. Then teach the words for the most likely one and say why you picked it.

## Steps

1. **Terms.** Give 8 to 12 terms, ranked by how much each would change what gets built. For each term give:
   - the word and its meaning in one plain sentence
   - the part of the user's description or code it names
   - one real project, paper or system that uses it that way, with a link
   - what it lets the user ask an agent for
2. **Neighbouring fields.** Pick 2 or 3 fields that solved the same shape of problem under other names. For each, say what carries over, where the analogy breaks, and which terms come back.
3. **Gaps.** Name what the user did not mention but should care about.
4. **Rewrite.** Rewrite the user's description with the new words. Keep their scope, constraints and uncertainty. Do not add requirements they did not state.

## Citations

Open every link and confirm the source uses the term that way. Cut any citation you cannot confirm. A term whose citation was cut stays only if you label it as unconfirmed. If you cannot open links in this session, say so once and give no links, rather than citing from memory.

No padding. Stop after the rewrite. Do not start building unless the user asks.

## Attribution

Adapted from Lauren Tan's pstack `reframe`, cursor/plugins commit `9e278fe4d4ecd8bfe98b1b79bf4be662efb338cc`. The input rules, the handling of unconfirmed citations and the stop condition are maintained locally. See [LICENSE.txt](LICENSE.txt).
