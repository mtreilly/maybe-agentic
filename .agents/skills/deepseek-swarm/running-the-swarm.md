# Running the swarm in T3

Start with [raw-steering](../raw-steering/SKILL.md) and [better](../better/SKILL.md). Check what earlier work already established. Use [search-smuggling](../search-smuggling/SKILL.md) before dividing the search. If there’s a finite set to cover, divide the whole set without gaps.

## Time and effort

Follow [picking-models](../picking-models/SKILL.md) for DeepSeek and high effort. Use T3’s `orchestrator_capabilities` and `delegate_task`. Honour the user’s model, count, timing and approval boundaries. Default to 20 DeepSeek researchers in parallel. Scale up or down with the number of distinct questions worth answering and the capacity available.

Tell each researcher why their question matters, how much depth it warrants and any real deadline. Allow for checking the evidence and trying the strongest alternatives. As results come in, give promising leads more time where it could change the decision.

## What reaches a researcher

Use [prompting-models](../prompting-models/SKILL.md) and [working-with-other-agents](../working-with-other-agents/SKILL.md). Give each fresh researcher its open question and who covers adjacent ground. Label the user’s current root thread and environment separately from evidence threads. Point directly to the original files and attachments. Both sides read the user’s messages from the start, including corrections and what they were replying to.

Workers get a skill index. Loaded skills stay with the caller. Identify the researcher role and pass separate literal paths on the destination machine for `deepseek-swarm/SKILL.md`, raw-steering, working-with-other-agents, better, search-smuggling and the applicable task skills, including those the user invoked earlier for this work. Include [Dan Shapiro’s article](https://www.danshapiro.com/blog/2026/12/search-smuggling/) directly.

Check the first handoff in T3 activity. Did the researcher actually receive the user’s words and the skill contents? For web research, check that DeepSeek can reach original sources before scaling. Its search quota can run out while yours still works. If that happens, use direct sources and make the coverage gap clear.

## When results look thin

A missed correction, a biased query or an exhausted quota may affect the whole swarm. Send affected researchers the original pointer with `t3_thread_send` and check that the new answer reflects it. Whole-volume scans can hang. Keep local searches scoped to relevant directories and check the last activity on a suspected stall. Cancel a hung worker and reassign uncovered work.

Clean up scratch files. Keep completion counts out of chat. Distinguish shared findings from your own choice and preserve dissent. For an authorised cold review give the reviewer the raw sources, results and work without your interpretation.

## Synthesis and experiments

[Kit’s approach](https://x.com/kitlangton/status/2137251262165111275) uses 50 researchers on hard problems. Keep 20 as the default and expand where there’s fresh ground to cover.

For hard problems, use Gemini 4 Neon at xhigh to synthesise the findings when that model is authorised. Kit also suggests Gemini 4 Carbon. Check T3’s available effort settings first. Neon offers xhigh, while Carbon currently tops out at high. Respect the user’s model choice and the limits in [picking-models](../picking-models/SKILL.md).

Point the model at the original request, every researcher’s thread and the underlying sources. Ask what to try and what result would change the recommendation. The caller owns the experiment and the final decision. If the experiment contradicts the recommendation, feed the measurements back to the same model and revise the conclusion. Stay within the scope the user authorised.
