# Change workflow

OpenSpec 2.3.0 owns changes under changes/ and accepted specifications under specs/.
With Node >=22.20.0, run:

```sh
npx --yes @fission-ai/openspec@2.3.0 new change <change-name>
npx --yes @fission-ai/openspec@2.3.0 status --change <change-name> --json
npx --yes @fission-ai/openspec@2.3.0 instructions proposal --change <change-name> --json
npx --yes @fission-ai/openspec@2.3.0 validate <change-name>
```

Use the CLI's artifact instructions for proposal, design, specs and tasks.
Record the SEF impact analysis in the change design before implementation:
requirements, consumers, contracts, evidence, compatibility, authority and unaffected work.
Classify consequences as necessary, optional, speculative or unnecessary.
Only authoritative scope changes revise the current plan. An idea alone does not interrupt unrelated authorized work.
The graph impact command is not part of this baseline; inspect the affected sources directly.
