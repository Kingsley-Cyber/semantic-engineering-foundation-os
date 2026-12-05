---
name: kr-modeling
description: Knowledge-representation modeling for narrative and semantic work (TBox/ABox, events, reification, named graphs, SKOS, ir_map, provenance). Use when designing or revising ontologies, schemas, beats, or continuity rules.
---

# Knowledge-representation modeling

Pick the lightest formalism that preserves meaning. Default stack for this kit: a **property graph or OKF/YAML**, event-centric beats, reified facts, closed-world checks, SKOS vocabularies, and provenance tags. Full OWL reasoning is usually overkill.

## Building blocks

- **Triple / edge:** subject, predicate, object. Labeled property graphs may also put attributes on nodes and edges.
- **TBox vs ABox:** classes and constraints (`Character`, `Beat`) stay separate from instances (`Ren`, `Shot_04`).
- **Taxonomy:** the is-a tree (`Boxer` is-a `Character`).
- **Reification:** promote a fact to its own node so it can carry `valid_from`, beat, source, or holder. Required for beat-by-beat knowledge.
- **Hypergraph-style contacts:** one event can join more than two participants (attacker, limb, target, time) — model the event as a hub rather than flattening into pairwise edges.

## Time, events, and context

- Make **events** (beat, hit, reveal, betrayal) the hubs: participants, place, and time hang off them.
- Use **Allen interval algebra** for shot and beat timing: `before`, `meets`, `overlaps`, `during`, and the rest of the 13 relations when needed.
- Use **named graphs** for epistemic asymmetry: world-truth vs character-knowledge vs viewer-knowledge.

## Alignment, validation, provenance

- **Entity resolution:** `"the MC"`, `"Ren"`, and `"PROTAGONIST@20"` are one entity. Record the mapping.
- **Ontology alignment / `ir_map`:** explicit mappings between schemas, and between AST symbol IDs and OKF concept IDs. Never merge nodes because two local names collided.
- **Closed-world validation** for continuity: missing required slots are invalid, not unknown. Prefer SHACL- or JSON-Schema-style checks (or `validate_okf.py` for documents).
- Tag every claim `explicit`, `inferred`, or `assumed`. Provenance is the same idea as PROV-O.

## SKOS

Style, cinematography, and technique terms use `broader` / `narrower` / `related` (and `prefLabel` / `altLabel`) rather than loose tags. See `knowledge/_canon/skos-vocab-example.md`.

## When a thread gets too heavy

If the model is growing OWL layers, extra graph databases, or speculative formalisms that do not earn their keep, say so and propose the thinner path (YAML + validator + event hubs) unless the user has already required the heavier stack.
