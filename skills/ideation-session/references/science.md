# Why this works, and what the popular prompts overclaim

Read this when the person asks why the session is shaped this way, or brings a "mental graph" prompt built on
tree-, algorithm- or graph-of-thoughts or reasoning from the future. Give the honest version: these techniques
are real, but some claims made for them are metaphors. The skill keeps what holds and replaces what does not.

## The three prompt techniques

| Technique as usually prompted | Its research | What holds | What is a metaphor or an overclaim | What this skill does instead |
|---|---|---|---|---|
| Explore three subtrees in one pass, score each, mark `[DISCARD]`, backtrack and merge | Algorithm of Thoughts (Sel et al., 2023): in-context examples of search let a model explore within one call; tested on puzzles such as Game of 24 and mini crosswords. Tree of Thoughts (Yao et al., 2023) uses many calls | Showing a search pattern makes a model explore more within one answer | One pass cannot un-write anything, so "backtracking" restates a choice. Writing out discarded branches does not stop attention from following the obvious path: discarded text stays in context and can anchor the output | Three roads that differ on one axis; a kill with a reason; salvage, so that the dead road's best part survives. In live mode the person kills, so the judgment comes from outside the generator |
| Two conceptual pools and a "cross-attention bridge" between them | Graph of Thoughts (Besta et al., 2023): aggregation joins thoughts, and a thought's volume is the number of earlier thoughts that can reach it. Bisociation (Koestler, 1964) and conceptual blending (Fauconnier and Turner, 2002): new ideas from joining far-apart frames | Ideas that join distant frames carry new structure | A model cannot calculate its own cross-attention. Listing two pools only puts them in context, and nothing makes the final output use them | Pools from the person and from a far domain; bridge sentences ("X is Y, because Z"); and lineage: every final idea names its parents, and `board.py` counts them. That is thought volume you can check |
| Pin the climax T0 and reason backward to T-1 and T-2 | Reason from Future (Xu et al., 2025): reverse thought chains improve reasoning on benchmark tasks. Abduction (Peirce): infer the hypothesis that would make a fact a matter of course | Fixing the end first stops drift and forces you to invent structure | Benchmark gains on reasoning tasks are not proof of better creative work. "Inevitable" is a judgment, not a computation | A concrete end a stranger could check; two steps back; and the choice of the surprising yet inevitable precondition, not the first one |

Two more claims that often travel with these prompts:

| Claim | What the research says | What this skill does |
|---|---|---|
| "Score each path's cliché density 1 to 10" | LLM judges recognize and favour their own generations (Panickssery et al., 2024). A self-given number is uncalibrated | Name the defaults explicitly; judge distance in words, with a reason; let the person judge in live mode; use a separate judge when the stakes are high |
| "This prevents mode collapse" | Mode collapse after preference tuning is real, and asking for a spread of answers helps (Verbalized Sampling, Zhang et al., 2025). AI help makes individual ideas better rated but makes different people's ideas more alike (Doshi and Hauser, 2024) | The person's own specifics are the input no other session has. The defaults list makes the typical answer visible so the session can leave it |

## Why the session shape works

| Finding | Source | Where it shows up |
|---|---|---|
| The first ideas are the most common; originality rises the longer people keep going | The serial order effect (Beaty and Silvia, 2012) | Name the defaults, then push past them |
| Groups brainstorming out loud produce fewer ideas than the same people working alone, because they block each other | Production blocking (Diehl and Stroebe, 1987); brainwriting (Paulus and Yang, 2000) | Silent writing first in kit mode |
| Imagining a failure in advance surfaces risks people otherwise keep quiet | The pre-mortem (Klein, 2007) | The failure test in move 7 |
| Scenes grow when partners make concrete offers and build on them | Improvisation (Johnstone, *Impro*, 1979) | Reflect, offer, ask |
| Models handle "do not do X" worse than "do Y" | Negated prompts (Jang et al., 2022) | A short defaults list, then positive must-haves |
| Start from the effect and work back | Poe, "The Philosophy of Composition" (1846); Aristotle's *Poetics* on events that come unexpectedly yet in consequence of one another | Moves 1 and 2 |

## Sources and how sure each one is

Checked against arXiv's public index on 2026-12-06 (title, first author, year):

- Sel, B. et al. (2023). *Algorithm of Thoughts: Enhancing Exploration of Ideas in Large Language Models.*
- Besta, M. et al. (2023). *Graph of Thoughts: Solving Elaborate Problems with Large Language Models.*
- Xu, Y. et al. (2025). *Reason from Future: Reverse Thought Chain Enhances LLM Reasoning.*
- Zhang, J. et al. (2025). *Verbalized Sampling: How to Mitigate Mode Collapse and Unlock LLM Diversity.*
- Panickssery, A. et al. (2024). *LLM Evaluators Recognize and Favor Their Own Generations.*
- Jang, J. et al. (2022). *Can Large Language Models Truly Understand Prompts? A Case Study with Negated Prompts.*

From memory and not re-checked in this session (well-known works; verify before you quote them in print):

- Yao, S. et al. (2023). *Tree of Thoughts: Deliberate Problem Solving with Large Language Models.*
- Koestler, A. (1964). *The Act of Creation.* Fauconnier, G. and Turner, M. (2002). *The Way We Think.*
- Peirce, C. S. on abduction (*Collected Papers*, 5.189).
- Doshi, A. R. and Hauser, O. P. (2024). Generative AI enhances individual creativity but reduces the collective
  diversity of novel content. *Science Advances.*
- Beaty, R. E. and Silvia, P. J. (2012). Why do ideas get more creative across time? *Psychology of Aesthetics,
  Creativity, and the Arts.*
- Diehl, M. and Stroebe, W. (1987). Productivity loss in brainstorming groups. *Journal of Personality and Social
  Psychology.* Paulus, P. B. and Yang, H.-C. (2000). Idea generation in groups. *Organizational Behavior and Human
  Decision Processes.*
- Klein, G. (2007). Performing a project premortem. *Harvard Business Review.*
- Johnstone, K. (1979). *Impro: Improvisation and the Theatre.*
- Poe, E. A. (1846). "The Philosophy of Composition." Aristotle, *Poetics*, chapter 9.

The design choices drawn from these sources are `inferred`: they are this skill's reading of the research,
not results the papers report about ideation sessions.
