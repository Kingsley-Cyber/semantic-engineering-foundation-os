# Weighing evidence (Bayes)

Every rule this skill applies is a belief, not a law of nature. Some were proven in Studio, some only by the
open-source compiler, some came from documentation, and some came from another AI tool's analysis. They do not
deserve the same trust. On this project the open-source compiler accepted a pattern that Studio rejected, Studio's own
export lost control positions, and a third-party analysis invented a dozen columns. Treating all of those claims as
equally true would have broken the app.

So the skill keeps two ledgers and updates them as evidence arrives:

| Ledger | Holds | Script |
|---|---|---|
| `beliefs.yaml` | claims about Power Fx, Studio, SharePoint and the tooling, each with dated evidence | `scripts/beliefs.py` |
| `calibration.yaml` | each finding code's track record: how often its leads were real, and how often they were worth fixing | `scripts/calibrate.py` |

## Claims: log-odds updating

A claim starts at 50% unless the ledger sets a `prior`. Each piece of evidence multiplies the odds by its
likelihood ratio (LR): how much more likely that evidence is if the claim is true than if it is false.

| Evidence type | LR | Meaning |
|---|---|---|
| `studio_observed` | 10 | seen in Studio: an error message, the App checker, behavior in preview or play |
| `studio_indirect` | 2 | Studio evidence that only implies it, e.g. a formula with the pattern ran and nobody reported the predicted error |
| `ms_docs` | 8 | Microsoft Learn or the Power Fx repo states it |
| `compiler_test` | 20, or 1.5 for studio, sharepoint and export claims | reproduced with the pinned Microsoft.PowerFx compiler |
| `export_observed` | 6 | visible in a file Studio exported |
| `fix_worked` | 6 | a change based on the claim removed the problem in Studio |
| `owner_rule` | 10 | the app owner states it as a project rule |
| `tool_test` | 10 | a tool was run and the result seen (a linter, a search, another AI's output checked against the files) |
| `reasoning` | 2 | follows from documented semantics but was not tested |
| `third_party_ai` | 1.5 | another AI tool says so; nobody checked |

Evidence against a claim uses the same types with `against: true`, which divides the odds instead
(studio_observed against = 0.1, a failed fix = 1/6, studio_indirect against = 0.5).

The compiler gets a small LR for Studio claims on purpose: Microsoft.PowerFx 1.8.1 accepted
`IfError(ClearCollect(...), Notify(...))`, which Studio rejected on this project, so the two engines are related but not
the same.

`posterior = sigmoid(logit(prior) + sum(ln LR))`

## One fact, one count

Multiplying likelihood ratios is only right when each piece of evidence is independent of the others. Two kinds are not:

- **Repeats.** A second AI analysis that says what the first said, or the same argument restated, adds almost nothing:
  AI tools share training data and often echo what the owner pasted earlier. So `reasoning` and `third_party_ai` each
  count once per side, however many entries there are. Together they reach 2 × 1.5 = 3, about 75%, so a claim nobody
  has observed stays plausible. Counting repeats would have lifted `blank-default-selected-items` to likely (0.82) on
  AI prose alone.
- **Second looks.** When a new entry reports an observation already in the ledger (Admin works with the pattern, then
  the owner checks that exact formula in Studio), both entries stay, share a `fact:` key, and only the stronger counts.
  Record it with `beliefs.py add <claim> <type> "<note>" --same-fact "<words from the older note>"`.

Different observations count separately even when they agree: two screens, two error messages, two Studio sessions.

## Bands decide what to do

| Posterior | Band | Use |
|---|---|---|
| 0.95 and above | established | state it as fact and act on it |
| 0.80 to 0.95 | likely | act when the change is harmless or easy to undo; say "likely" |
| 0.50 to 0.80 | plausible | a hypothesis: apply only harmless changes, call them unconfirmed, and look for one observation that settles it |
| 0.20 to 0.50 | doubtful | do not act on it; mention it only when it comes up |
| below 0.20 | refuted | keep it in the ledger as a warning, because the claim tends to come back |

A claim backed only by `third_party_ai` and `reasoning` (1.5 × 2 = 3, about 75%) can never get past plausible, however
often they repeat.
Raising it takes an observation. This matches the job: Studio's behavior, not anyone's prose, decides what is true.

## Finding codes: Beta precision

Each code keeps counts of what its leads turned out to be:

- `fixed`: the lead was real and the formula changed
- `kept`: the lead was real but left on purpose (owner decision, intended duplication, too small to matter)
- `wrong`: the tool was wrong (not `false`, which YAML reads as a boolean)

`P(real) = (a + fixed + kept) / (a + b + n)`, from a Beta(a, b) prior set by the code's kind
(HARD 19:1, BUG 4:1, PERF 3:2, STYLE 2:2, INFO 1:1). HARD covers the exact checks that block a paste (schema, parser,
missing names); they always rank first, whatever their score. `P(fix | real) = (1 + fixed) / (2 + fixed + kept)`.
Triage priority is `P(real) × P(fix | real) × weight`, with weights HARD 5, BUG 3, PERF 2, STYLE 1, INFO 0.5. When a code
names the claim it rests on (`rule:` in calibration.yaml), the triage line also prints that claim's band, and the band
sets the advice: a doubtful or refuted rule reads "not a bug on current evidence", a plausible one "harmless fixes only".
The two ledgers answer different questions (is the rule true; how often does this detector's lead turn out real), so one
Studio observation can update both, but triage never multiplies them into one number. With fewer than
5 recorded outcomes the prior still dominates, and the triage output marks the code "thin".

## The update loop

1. Before acting on a claim from anyone, look it up: `python3 scripts/beliefs.py show --grep <words>`.
   An unknown claim enters as `third_party_ai` (or `reasoning`) with `beliefs.py new`.
2. After triage, record what each lead turned out to be:
   `python3 scripts/calibrate.py record IFERROR-TYPE --fixed 2 --wrong 1 --note "..." --project <name>`.
3. When Studio confirms or contradicts a claim (an error, a clean App checker, a fix that worked), add it:
   `python3 scripts/beliefs.py add <claim-id> studio_observed "what was seen, where"`.
4. `python3 scripts/beliefs.py render` rewrites `powerfx-facts.md` from the ledger, so the facts file always shows the
   current band. Edit the YAML, never the rendered file.

Never delete evidence to change a result. A claim that was wrong keeps its history, so the next session can see why the
skill changed its mind.

## Worked example: IFERROR-TYPE

The claim is that Studio rejects `IfError` when the value is a table and a fallback is Boolean.

| Evidence | LR | Odds |
|---|---|---|
| prior | | 1.00 |
| ADR Rev 1.1: King saw "Invalid argument type (Boolean). Expecting a Table value instead." in Studio | 10 | 10.0 |
| Microsoft.PowerFx 1.8.1 accepts the pattern (compiler_test against, studio scope) | 0.67 | 6.67 |
| King's Admin works with the same pattern still in btnAdminRosterSync (studio_indirect against) | 0.5 | 3.33 |
| Approval's App checker listed only warnings while two such IfErrors were on the screen (studio_indirect against) | 0.5 | 1.67 |
| Microsoft Learn: "the types of all arguments to IfError must be compatible currently", in a note that also says the behavior is "in process for a change" (counted as reasoning, since the doc itself says it may be stale) | 2 | 3.33 |

That gives a posterior of about 0.77, so the claim is plausible. The check stays, because the `!IsEmpty(...)` wrap is harmless
either way, but the skill reports it as a lead with a safe fix, not a confirmed bug. One clean Studio test, the bare
pattern alone in a new button, would settle it either way.
