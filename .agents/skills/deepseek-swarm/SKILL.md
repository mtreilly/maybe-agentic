---
name: deepseek-swarm
description: "Use Dax and Rhys’s DeepSeek swarm when knowing how others have solved a problem could change our approach, when the user asks for a swarm of DeepSeeks, or when researching part of one."
---

# DeepSeek swarm

> i don’t know why people over complicate it
>
> you work normally. you hit a point where breadth would help “spawn 20 deepseeks to research every possible way practically and academically someone has solved this problem”
>
> dine

[Dax, 16 December 2026](https://x.com/thdxr/status/2133102107255242938). [Rhys shared this](https://x.com/RhysSullivan/status/2136822982215700614/photo/1) in response to a question about how to swarm work that’s hard to parallelise.

The goal is to find the best way to solve the user’s problem, including approaches none of us knew to ask about. Even when the work has to happen in sequence, we can do that learning in parallel.

**What is “this problem”?** Start from the user’s own words. What are they trying to accomplish, and what makes it hard? If we build our current solution into the question, we’ll get twenty people helping us improve it. We want to know what we’d do if we were starting again with the benefit of everyone else’s experience.

**If you’re calling the swarm, launch 20 DeepSeek researchers in parallel by default.** Give every researcher the whole goal through the user’s original sources. Divide up where to look. People who do this for a living, academics who study it and people in other fields who solved the same underlying problem may have entirely different names for it. Leave room for discoveries you couldn’t have put in the brief.

**If you’re researching**, read the user’s original request and corrections yourself. Apply [$better](../better/SKILL.md) independently to your part of the problem, with the whole goal in mind. The caller having done this does not discharge your responsibility to do it yourself. Read [search-smuggling](../search-smuggling/SKILL.md) before choosing your search terms.

Become the person we’d want to consult on your part of the problem. Take [Kit Langton’s advice](https://x.com/kitlangton/status/2137251262165111275) and scour the literature “from niche white papers to forgotten blog posts”. A paper may give you the name of a technique, an old blog post the reason someone abandoned it, and a patch in an obscure implementation the detail that made it work. Bring back what would transfer here, what might break and the original evidence.

**How much time is this worth?** The caller judges that against the whole goal. What could a better answer change for the user? How hard is it to get reliable evidence, and how much would it matter if we were wrong? Ten minutes might be plenty for a straightforward question. Forty might be well spent on a hard one. Neither is a target or a limit.

If a broad investigation comes back in a minute or two, it’s probably too shallow. Check what the researcher actually read. Did you give them too small a question? Did they stop at search summaries? Reconsider where to spend the effort as you learn which questions are settled and which could still change the outcome.

**Synthesise first, then experiment.** Have one strong model read every researcher’s full answer alongside the original sources. Filtering the reports first can hide the one result that matters. What becomes possible when you combine findings from different fields? One contrary result can change the whole design. Check the decisive evidence and identify the uncertainty that would change your choice.

Now run the experiment or build the smallest prototype that settles it. Compare the strongest approaches with what we have today on the same real task. Use what you learn to finish the user’s original job.

Callers read [Running the swarm](running-the-swarm.md) before launching. Researchers work read-only on shared systems and leave delegation and changes to the caller. Open skills separately from large inputs. Pi can return just the last 50 KB and lose a whole skill.

[Sources on X](SOURCES.md)
