---
name: cpcs-research
description: Inductive & Research Understanding skill for CPCS (`cpcs-research`). Orchestrates the 4-pass LLM Iterative Knowledge Understanding Loop (Understand -> Challenge -> Reconcile -> Apply/Simulate Director Decisions -> Critique/Revision) over 2–4 research documents, as well as empirical render-outcome & testimonial learning, to grow the Plane 2 Second Brain with curator governance.
---

# CPCS Research (`cpcs-research`) — Iterative Knowledge Understanding & Second-Brain Growth Skill

Use `cpcs-research` whenever the task is **inductive / research-driven** rather than single-shot prompt generation:
- Ingesting, challenging, reconciling, and operationalizing **2–4 research papers or technical documents** into the CPCS Second Brain (`lab/second_brain/`).
- Testing whether a candidate research concept actually changes a concrete video **Director decision** (`decision_changed`) on simulated scenes before admitting it.
- Capturing **human render feedback / testimonials** (`cpcs.record.testimonial.*`), comparing rendered videos against Pegasus Video Observation Graphs (`cpcs.video.*`), and distilling scoped failure cards or working patterns (`cpcs.experiment.accept`).

> **Boundary Law (`AGENTS.md`)**: Research files and LLM extractions **propose**; deterministic validation (`validate.py`) and explicit curator promotion (`cpcs.curate.promote`) **decide** repository truth. Never block fast deductive prompt generation (`cpcs-direct`) on offline research ingestion.

---

## 1. The 4-Pass Iterative Knowledge Understanding Loop (Literature & Research Intake)

When given 2–4 related research documents (in `research/` or `references/staging_sources/`), reproduce the full iterative research-critique workflow inside CPCS using [`lab/second_brain/src/iterative_research_loop.py`](file:///Users/king/cpcs-research-backfill/lab/second_brain/src/iterative_research_loop.py) (`cpcs.research.iterative_loop`):

```text
2–4 Research Documents + Live Plane 2 Graph + Historical Decisions
   ↓
Pass 1 — LLM Understands (Whole-document claims, mechanisms, source boundaries, candidate concepts)
   ↓
Pass 2 — LLM Challenges (What is missing? What is ambiguous? What can't a Director use? What is unsupported?)
   ↓
Pass 3 — LLM Reconciles (Compare against live concepts.jsonl, edges.jsonl, mappings.jsonl, rules.jsonl)
   ↓
Pass 4 — LLM Applies (Simulate concrete Director problems & prove which directing decisions change)
   ↓
Critique → Revision → Reassessment (Bounded passes with explicit stopping rule)
   ↓
18-Question Application Closure & Curator Promotion Packet (validate.py / curate.py)
```

### Step-by-Step Execution

#### Step 1: Anti-Reingestion & Hash Guard (`ADR-016`)
Before extracting any `.md` document, verify its SHA-256 against the lock registry from the repository root so already-extracted sources are never duplicated:
```bash
python3 lab/scripts/check_md_ingestion_guard.py --check <PATH_TO_MD>
```

#### Step 2: Run the 4-Pass Iterative Understanding Loop
Invoke `cpcs.research.iterative_loop` via `./bin/cpcs` (or run the 4 passes as structured Host-LLM reasoning rounds with source-bound quote verification):
```bash
./bin/cpcs cpcs.research.iterative_loop '{
  "document_paths": [
    "research/<PACKAGE_1>/paper/<DOC_1>.md",
    "research/<PACKAGE_2>/paper/<DOC_2>.md"
  ],
  "max_iterations": 3
}'
```

During the 4 passes, enforce these strict epistemic standards:
1. **Pass 1 — Understand (`DocumentUnderstanding` + `AtomicUnit`)**:
   - Identify the central thesis, intended CPCS capability, cross-section dependencies, and exact verbatim quote spans (`locator` + `content_sha256`).
   - Classify each extracted unit across the **4-D Epistemic Firewall** (`claim_kind` $\times$ `support_level` $\times$ `evidence_source_kind` $\times$ `applicability_scope`).
2. **Pass 2 — Challenge (Adversarial Director Critique)**:
   - Challenge every extracted claim:
     - *Is this merely descriptive theory, or does it specify an observable visual/acoustic mechanism?*
     - *Where are the unstated boundary conditions (e.g., works for 2D cel animation on twos, fails on photoreal live-action faces)?*
     - *Which claims lack empirical support in the cited text?*
3. **Pass 3 — Reconcile (Plane 2 Graph & Ontology Alignment)**:
   - Compare each candidate concept against live `lab/concepts.jsonl`, `lab/second_brain/curated/edges.jsonl`, `mappings.jsonl`, and `rules.jsonl`.
   - Classify each candidate's disposition:
     - `extend_existing_concept` (attach new mapping, claim, mechanism, or edge to an existing `c_*` concept),
     - `propose_new_concept` (genuinely new operational capability with required `requires`/`part_of` prerequisite edges),
     - `reject_non_operational` (textbook background with no directorial control impact).
4. **Pass 4 — Apply (Counterfactual Director Simulation & 18-Question Closure)**:
   - Test each surviving candidate against 2–3 concrete scene briefs:
     - **Counterfactual Test**: *What specific directing decision (`scene`, `actions`, `interactions`, `camera`, `performance`, `audio`, `style_locks`), verification observable, or provider loss report changes when this concept is recruited vs. omitted?*
     - If removing the concept changes **zero** decisions, constraints, or verification checks, classify it as `RESEARCH STORED BUT NOT YET OPERATIONALLY INTEGRATED`.
   - Complete the **18-Question Application Bundle (`ADR-017`)**:
     - Relevance (`intent_triggers`, `scene_conditions`, `domain_profiles`, `exclude_when`)
     - Decision target (`owner_plane` `01`..`07`, `target_canonical_paths`, `decision_changed`)
     - Constraints (`preconditions`, `invariants`, `synergies`, `conflicts_with`)
     - Realization (`realization_rules`, `carrier_preferences`, `degradation_policy`)
     - Verification & repair (`verification_hooks`, `failure_modes`, `repair_hooks`, `abstain_conditions`)

#### Step 3: Deterministic Validation & Promotion Preparation
Validate all staged artifacts and prepare the curator promotion review packet:
```bash
python3 lab/second_brain/src/validate.py staging && python3 lab/scripts/sync_repo.py --check
```

---

## 2. Empirical Render Outcome & Testimonial Learning Loop

When learning from **real video renders, human feedback, or reference videos**:

1. **Capture Exact Human Feedback (`cpcs.record.testimonial.capture`)**:
   - Bind the user's verbatim remarks to the exact rendered artifact bytes (`sha256`).
2. **Source-Spanned Normalization (`cpcs.record.testimonial.review`)**:
   - Ground every passed/failed dimension in exact quote spans from the human remark.
3. **Pegasus / VOG Gap Analysis (`cpcs.video.research_gaps` & `cpcs.video.comparison.lens`)**:
   - Keep the per-video Video Observation Graph (VOG) separate from the reusable Plane 2 Knowledge Graph (`AGENTS.md` `graph_separation` law).
   - Compare expected canonical score observables against measured video observations.
4. **Controlled Experiment Acceptance (`cpcs.experiment.accept`)**:
   - Only after all arms of a controlled A/B comparison have verified artifacts and reviewed testimonials, run `cpcs.experiment.accept` to emit candidate working patterns, failure cards, or scoped weight updates for curator review.
