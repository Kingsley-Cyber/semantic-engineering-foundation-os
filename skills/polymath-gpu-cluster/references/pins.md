# Frozen release identity + addresses

Update ONLY when the owner re-qualifies a new build. These are load-bearing —
the routing gate verifies them on every production flip.

## Encoder (relex sidecar)
- model id:        knowledgator/gliner-relex-large-v1.0
- revision:        4aedc9226a5ac9e2f6b5ea3e91c1ee577c88a290
- weights_sha256:  7c5bd751e1b24e4254d70fe4355a986cd65400676ce3735f7752429fcc26960a
- thresholds:      entity 0.30 / relation 0.30
- contract:        relex-infer-v1
- port:            8737
- releases:
  - relex-large-mps-sidecar-v1   (Mac host, MPS, fallback env chain)
  - relex-large-cuda-sidecar-v1  (RTX, CUDA, PRODUCTION — qualified 2026-08-09)

## Addresses
- Mac Studio (orchestrator, system of record): 192.168.1.84
- RTX 6000 Pro workstation (GPU):               192.168.1.83
- NFS export (Mac → RTX, IP-locked to .83):
    /Users/king/PolymathRuntime/volumes/ingest-drop-off   (ro)
    /Users/king/PolymathRuntime/volumes/ingest-files      (rw)

## Control-plane ports (Mac, published on 0.0.0.0)
- Mongo 27017 · Qdrant 6333 · Neo4j 7687 · Redis 6379 · LiteLLM 4000

## Routing control document (Mongo `extraction_engine_routing`, _id: "primary")
- sidecar_url, expected_release, mode (production|qualification)
- qualified_releases[]  — a release serves production ONLY if listed here
- wake.mac_address, wake.sidecar_url  — for polymath_wake_extraction_engine

## Interpreters / repo
- Mac repo:   /Users/king/polymath_v3.3   (branch: main after PR#15 merge)
- Mac python: local_ghost_b/.venv/bin/python  (run pytest from repo root)
- RTX repo:   ~/polymath-worker (worker node) · ~/relex-sidecar (sidecar)
