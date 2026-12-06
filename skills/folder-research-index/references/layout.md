# Layout (create only what the folder lacks; existing structure wins)

```
<root>/
├── INDEX.md              entry point: links every area below
├── HANDOFF.md            contract, status, open loops, decisions waiting, next actions, reproduce
├── INVENTORY.md          derived: every file, size, sha256, kind
├── SNAPSHOT.json         derived: hashes of records, passages, generated artifacts, copies; tool versions
├── .lintignore           globs lint_refs.py skips (frozen evidence only; say why in a comment)
├── COPIES.json           every generated copy (installed skill, vendored script) and its single source
├── sources/              originals, never edited; README lists source records
│   └── text/             extracted text layers per source (+ page maps, OCR pages)
├── research/             one English digest per source; README is the reading order
├── records/              canonical knowledge records (record-format v1), one per file
│   └── <type>/           source/ representation/ construct/ concept/ configuration/ claim/ mapping/
│                         output_spec/ figure/ trace/ decision/ experiment/ edge/
├── schemas/              published schemas (pristine) and repaired/profile schemas (named as such)
├── tools/                registered scripts for extraction, conversion, calculation, verification
│                         (AI video prompts: <format>_check.py, mechanics_check.py, explain_<format>.py)
├── prompts/              prompt families: builders (build_*.py), generated prompts, change logs (fixes_*.md), check logs
├── experiments/          one folder per frozen experiment or render: exact prompt, manifest with hashes and the verbatim report
├── evidence/             verification receipts (logs of checks), frozen successful artifacts
├── docs/                 architecture, decisions narrative, findings, build history
│   ├── representations/  one spec per notation / schema / format / invented language
│   │                     (+ <format>.schema.json, <format>.minimal.txt, <format>.validation.log)
│   ├── outputs/          one spec per prompt / template / output family
│   │   ├── <family>-manual.md   AI video prompts: authoring manual for other models (templates §video-manual)
│   │   └── manual-test/         a weaker model's prompt written from the manual alone + its check logs
│   └── projections/      one preservation/loss audit per conversion
├── figures/              PNG crops of consequential figures, tables, equations, schema listings
└── graph/                derived: graph.json, graph.html, passages.json
```

Rules:
- `records/` is the only knowledge store. `graph/`, `INVENTORY.md`, and indexes are rebuilt from it.
- Scene- or experiment-specific state lives in `experiments/`, never in `records/concept`.
- Copies are generated from their source and listed in COPIES.json; `snapshot.py verify` catches drift.
- Two git repositories side by side are fine when ownership differs; one entry-point `INDEX.md` at the working root links both.
