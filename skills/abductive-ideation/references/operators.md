# The three operators

Each operator turns nodes the graph has into a node it lacks. Each has a procedure, a test and a typical way to fail.
The examples come from three unrelated fields on purpose: the operators do not depend on the subject.

## Contents

1. Cross-cluster aggregation
2. Contradiction triangulation
3. Structural isomorphism
4. Using the branches as catalysts
5. Fitting a new concept to the domain's schema

## 1. Cross-cluster aggregation

**Form:** `{v1 … vk} → v+`, with 2 to 4 inputs from different clusters and no direct edge between any two.

**Procedure**

1. Take a pair from the audit's Collisions or Distant pairs. Prefer rare mechanisms: two nodes whose facet values few others share.
2. For each input, write its one defining mechanism in a verb phrase ("delays a reward", "taxes a transfer").
3. Ask what happens when one actor runs both mechanisms at once on the same object.
4. Name the property of the result that neither input has. That property is the idea. If you cannot name it, drop the pair.
5. Add a third input only if it changes the property.

**Test (ablation):** remove one input. If the idea still stands, the removed input was decoration.

**Failure modes**

- *Flavouring*: "A, but about B". One input does all the work. Fails the ablation test.
- *Listing*: the result has both properties side by side and nothing new.
- *Neighbours in disguise*: the inputs share a parent or a direct edge. The checker rejects this.

**Examples**

| Field | Inputs | Emergent node | Property only the combination has |
|---|---|---|---|
| Codebase | retry queue (jobs) + feature flag (config) | Probation flag | A feature that turns itself off after N failures and re-enters through the queue |
| Story world | tide calendar (geography) + debt law (courts) | Tidal debt | Obligations that fall due only when a place is reachable |
| Product line | loyalty points (marketing) + spare-parts stock (service) | Repair credit | Unused loyalty turns into a reserved part before the device fails |

## 2. Contradiction triangulation

**Form:** two nodes or edges that pull opposite ways → a **bridge node** under which both hold.

**Procedure**

1. Take a pair from the audit's Oppositions. The best pairs are the same on one axis and opposite on another.
2. Name the axis of opposition in one word (speed, access, trust, cost).
3. Find the hidden variable both sides assume is fixed: time, place, actor, scale or who pays.
4. Split on that variable so each pole holds in its own region.
5. Write the loop: at least three steps where the last step's output is the first step's input.
6. Fill `loop_return` in the trace with what feeds back.

**Test:** the bridge is not a compromise (half of each pole) and not a toggle (one pole, then the other). Each pole must hold at full strength somewhere in the loop.

**Failure modes**

- *Averaging*: "moderate amounts of both".
- *Scheduling*: "sometimes A, sometimes B", with no mechanism that decides.
- *Fake opposition*: the two nodes differ but do not conflict. If the graph marks no opposition, the checker warns and you must state the conflict in `trace.opposition`.

**Examples**

| Field | Poles | Bridge node | Loop |
|---|---|---|---|
| Codebase | strict schema validation vs fast ingest | Quarantine lane | Accept all → validate off the hot path → reject into a lane that feeds the next schema revision |
| Story world | an oath that cannot be broken vs a hero who must betray | Oath escrow | The oath is held by a third party → betrayal pays the escrow → the payment renews the oath to a new holder |
| Product line | free tier that grows users vs paid tier that funds support | Sponsored seat | A paid seat funds a free seat → the free user's usage data lowers support cost → savings fund more seats |

## 3. Structural isomorphism

**Form:** a pattern of typed edges that exists on node set S, mapped onto a different node set T, where at least one mapped edge or node is missing in T. The missing piece is the unstated concept.

**Procedure**

1. Take a row from Transfer candidates, Holes, Empty cells or Endemic values. Or pick a well-formed subgraph and look for a region that lacks it.
2. Write the source pattern as edges that exist: `[subject, relation, object]`. The checker verifies each one.
3. Map every source node to a target node. Write `NEW: name` where the target does not exist yet.
4. List which mapped edges the graph lacks. That list is the gap.
5. Ask why the gap exists. Two answers are both useful: "the source forgot it" (fill it) or "the target region forbids it" (the reason is itself a finding).

**Test:** the mapping keeps relations and roles. Two nodes with similar names or topics are not a mapping.

**Failure modes**

- *Surface analogy*: "both are about water".
- *Full image*: every mapped edge already exists. Nothing is unstated; the checker rejects it.
- *Fixed point*: a node maps to itself. That is the same subgraph, not a second one.

**Importing a pattern from outside the graph.** A lens from Layer 2 (say, economics) can supply the source pattern. Then the graph cannot verify the source edges. Handle it in one of two ways: add the lens's pattern to the graph as nodes marked with their own cluster and provenance `assumed`, or record the idea under the operator the graph can verify and describe the lens in `non_obviousness`. Do not present an outside pattern as an edge the source wrote.

**Examples**

| Field | Source pattern (exists) | Mapped onto | Missing piece |
|---|---|---|---|
| Codebase | `migration -reverted_by-> down script` in the SQL module | the search-index module | An index rollback artefact: nothing reverses a reindex |
| Story world | `guild -licenses-> craft` for smiths and weavers | healers | A healers' licence, or the reason healers are unlicensed |
| Product line | `device -has-> trade-in path` for phones and laptops | headphones | A trade-in path, or a stated reason there is none |

## 4. Using the branches as catalysts

The Layer 2 branches are not ideas yet. They are raw mechanisms.

- For aggregation, merge the strongest non-overlapping parts of the two branches that differ most.
- For triangulation, pick the two branches with a real trade-off and resolve it.
- For isomorphism, use a branch's mechanism as the pattern to look for in the graph.

Mark each branch `kept`, `merged` (name the idea it went into) or `killed` (give the reason).

## 5. Fitting a new concept to the domain's schema

Most domains have rules of form: every component has an owner, every claim has a source, every character has a want.
The audit's typed patterns show these rules as near-complete coverage.
When an idea adds a node, add the nodes its type requires, and say how the new node differs from its nearest existing neighbour of the same type.
List them under `fills` and `differs_from` in the idea. An idea that adds half a unit leaves a new open slot behind.
