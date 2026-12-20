# Semantic contracts

Humans and coding agents keep editing Markdown, YAML and TOML.
The compiler in `kernel/semantic.py` projects those files into RDF at runtime.

| File | Role |
|---|---|
| `sef.ttl` | OWL/RDFS classes, relationships and bi-temporal properties |
| `shapes.ttl` | Closed-world SHACL drift contracts |
| `prefixes.ttl` | Shared prefixes for SPARQL constraints |

Stage 1 runs `owlrl` and materializes inferred triples.
Stage 2 runs `pyshacl` on the reasoned graph.
SHACL never performs reasoning.
