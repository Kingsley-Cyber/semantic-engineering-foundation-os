# Semantic Engineering Foundation OS (SEF-OS)

A reusable engineering operating environment for LLM coding agents. It keeps development state on
disk so sessions and compaction cannot erase it, makes every repository self-describing, holds one
versioned library of skills and OKF knowledge, gives new projects a baseline they can upgrade, and
builds an Architecture Intelligence Graph so agents plan changes against real relationships.

**Status: planning (P0 + P0b).** The architecture package and a graph prototype exist; nothing is installed or
enforced yet. Start with [PLAN.md](PLAN.md), then [architecture/index.md](architecture/index.md).

| File | Purpose |
|---|---|
| [PLAN.md](PLAN.md) | The plan: problem, goals, architecture, roadmap, open decisions |
| [AGENTS.md](AGENTS.md) | How an agent works in this repo (`CLAUDE.md` imports it) |
| [development/SESSION_STATE.md](development/SESSION_STATE.md) | Current state and next action |
| [development/IDEAS.md](development/IDEAS.md) | Ideas log, `I-###` |
| [development/DECISIONS.md](development/DECISIONS.md) | Decisions, `D-###` |
| [sources/INDEX.md](sources/INDEX.md) | Verbatim inputs `S1`–`S9` with hashes |
| [prompts/index.md](prompts/index.md) | Prompt index, `PROMPT-###` (OKF bundle) |
| [architecture/index.md](architecture/index.md) | Architecture package: the 24 S7 deliverables, graph, views (OKF bundle) |
| [tools/sef_graph.py](tools/sef_graph.py) | Graph compiler and queries (`compile`, `check`, `why`, `impact`, `context`, `gaps`, `ladder`, `evidence run`) |

## Tree

```
semantic-engineering-foundation-os/
├── AGENTS.md
├── CLAUDE.md
├── PLAN.md
├── README.md
├── architecture/
│   ├── index.md, log.md
│   ├── 01-premise.md … 13-open-items-and-adversarial.md
│   ├── graph/          vocabulary.yaml, intent/architecture/operations/planning.yaml,
│   │                   evidence.yaml, inventories/, graph.json (generated)
│   ├── register/       register.yaml
│   ├── views/          generated views (incl. queries.md)
│   └── registries/     generated registries
├── development/
│   ├── DECISIONS.md
│   ├── IDEAS.md
│   └── SESSION_STATE.md
├── prompts/
│   ├── index.md
│   ├── log.md
│   └── PROMPT-001 … PROMPT-004
├── sources/
    ├── INDEX.md
    ├── MANIFEST.json
    └── 2026-12-04_S1 … S9 source files
└── tools/
    ├── sef_graph.py
    └── test_sef_graph.py
```

## Check

```bash
python3 tools/sef_graph.py check
python3 -m unittest tools.test_sef_graph
```
