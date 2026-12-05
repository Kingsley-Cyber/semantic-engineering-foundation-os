---
name: polymath-gpu-cluster
description: "Stand up, operate, and troubleshoot the two-machine Polymath ingestion cluster — a Mac Studio orchestrator (system of record) plus an RTX GPU workstation that serves the extraction encoder AND runs a second ingest worker. Use for: qualifying/routing the GPU encoder, waking the GPU box on demand, adding the RTX as a worker node over NFS, scaling worker parallelism, and diagnosing ingest stalls. Trigger: /polymath-cluster"
---

# Polymath GPU Cluster

Two machines, one durable ingest queue. This skill is the operating manual for
both sides. It is meant to be **edited** as the setup evolves — when a step
changes, update it here so the next agent (on either machine) inherits it.

## Topology (the mental model)

```
  MAC STUDIO (192.168.1.84)                 RTX WORKSTATION (192.168.1.83)
  ─ system of record ─                      ─ GPU compute ─
  Mongo · Qdrant · Neo4j · Redis · LiteLLM  relex CUDA sidecar :8737 (production)
  backend + MCP                             ingest worker (2nd node, optional)
  ingest worker(s)  ───── durable queue ─────┘   (drains SAME queue via LAN)
        │                                    NFS-mounts the Mac's file spool
        └── routes production inference ─────────► the RTX sidecar
```

Invariants that must never break:
- **Mac is the single system of record.** Never run Mongo/Qdrant/Neo4j on the RTX box.
- **One release-pinned encoder.** `knowledgator/gliner-relex-large-v1.0`,
  rev `4aedc9226a5ac9e2f6b5ea3e91c1ee577c88a290`, thresholds 0.30/0.30. Any new
  device/build serves production ONLY after the qualification battery passes.
- **Fail-closed.** Encoder unreachable → items park `failed_recoverable` and
  auto-resume; never a silent fallback model.
- **The human boundary.** Agents operate *through* built seams (MCP tools, the
  routing doc). Three things always need a human once: `sudo` on the Mac, the
  Docker Desktop WSL-integration toggle on Windows, and a full RTX cold-boot
  login (WSL runs under the user session — *sleep→wake* is autonomous, full
  shutdown is not).

## What an agent CAN do autonomously (via MCP)

Read `polymath_extraction_engine` (device/pins/load), then:
- `polymath_wake_extraction_engine` — Wake-on-LAN the RTX box (needs its MAC
  stored on the routing doc; see Runbook §D). Because it *resumes*, WSL + the
  systemd sidecar + Docker + the worker all come back on their own.
- `polymath_set_extraction_engine` — route production to a sidecar URL; pin-
  verified and qualification-gated (refuses unqualified/mismatched builds).
- `polymath_set_engine_throughput` — VRAM budget knob (8–60GB) on batched builds.
- Ingest lifecycle: `polymath_plan_ingestion` → `create_corpus` /
  `upload_document` → `get_ingest_status` → `verify_ingestion` (the mandatory
  gate: `safe_claims` + `vector_conservation.holds`).

The full autonomous loop: wake → verify pins → route → ingest → verify → route
back to MPS → box idles to sleep. See `references/agent-loop.md`.

## Observe & operate — never guess, ask durable state

- Fleet glass box: `GET /api/health/fleet` on the Mac backend, or MCP
  `polymath_fleet_status` — every worker (identity, heartbeat, live/dead),
  every running item (file/stage/heartbeat), queues, measured throughput.
- Engine glass box: `GET /api/health/engine` / MCP `polymath_extraction_engine`.
- Container PID rule: worker owner strings end in `<container_id>:<pid>` —
  that pid lives INSIDE the container's namespace (main process = PID 1).
  Host PIDs never map; operate only via `docker exec` / `docker top` /
  `docker restart`. Restarts are always safe: leases release on clean stop,
  and a killed runner's lanes are adopted within minutes. [Runbook §E]
- Direct control: `ssh polymath-rtx '<cmd>'` (after §E.4 bootstrap) — full
  shell on the GPU box; lane-manager API for capacity ops; mailbox for
  async notes only. Fleet sizing doctrine in §E.5 — read it before
  touching worker counts, farm sizes, or memory caps.

## Setup — do these in order

The detailed, copy-pasteable version of each is in `references/runbook.md`.
Summary of the gates:

1. **RTX sidecar (encoder)** — `scripts/setup_relex_sidecar_cuda.sh` on the RTX
   box: pinned deps, weights sha-verify, systemd supervision. THEN qualify from
   the Mac (battery + digest) and record via `engine_routing`. [Runbook §A]
2. **RTX worker node (optional, doubles CPU throughput)** — NFS file access +
   dockerd-native NFS volumes + LAN control-plane env. [Runbook §B] Blocks on:
   Mac `sudo` NFS relaxation, Docker Desktop WSL toggle, 4 DB secrets on the box.
3. **Wake-on-demand** — BIOS WoL, boot-task At-Startup, store the MAC. [Runbook §D]

## Scaling knobs (Mac side, live)

- `INGEST_WORKER_MEM_LIMIT` (.env) — per-worker RAM. Books need ~5GB each.
- `INGEST_MAX_ACTIVE_BATCHES=1` (.env) + `docker compose ... up -d
  --scale ingest-worker=N` — **N workers = N corpora truly parallel** (each its
  own process/core/GIL). WITHOUT the cap, one process hoards every corpus lane
  and the fleet idles on "lane owned" — the single most important throughput fix.
- RTX worker node = one more lane-owner on the fastest CPU.

## Troubleshooting (hard-won; extend this list)

- **Stall / "done" barely moving**: `item done ≫ doc queryable` (enrichment
  tail). Check `docker stats` — if only ONE worker burns CPU while siblings idle
  on "lane owned", the batch cap is missing (see Scaling).
- **`access denied by server` on NFS mount**: macOS nfsd rejects NAT'd
  (non-reserved) source ports. Fix on Mac: `references/runbook.md §B-fix`.
- **Docker won't start on RTX**: junction at `%LOCALAPPDATA%\Docker\wsl` + stale
  AF_UNIX sockets. Fix chain in `references/runbook.md §B-docker`.
- **`whatsmyuri` shows wrong IP**: red herring — dockerized Mac stores report the
  Docker proxy hop, not the LAN client. Native nfsd sees the true source.
- **Lease cleanup**: `ingest_lane_leases.delete_many({})` targeting DEAD owners
  only — a blanket delete while workers are live kills their lanes mid-run.
- **After any image rebuild**: `docker builder prune -af` (cache regrows ~20GB).
- **Torn write** (`qdrant_written=True` but vectors missing → verify fails):
  clear the flag + requeue `failed_recoverable`; the retry re-embeds.

## Files
- `references/runbook.md` — every command, both machines, copy-pasteable.
- `references/agent-loop.md` — the autonomous wake→ingest→release loop.
- `references/pins.md` — the frozen release identity (model, sha, ports, IPs).
- `scripts/setup_relex_sidecar_cuda.sh` — RTX sidecar bring-up (canonical copy).

## Security note
DB/API secrets authenticate the worker to the Mac's stores — unavoidable for a
two-machine design. NEVER paste them into a chat or commit them anywhere public
(private→push→delete→public still leaks via git history). Move them machine-to-
machine over the IP-locked NFS share or type them locally. If any leak, rotate
by blast radius: internet-facing tokens first (Cloudflare/tunnel), then tunnel-
reachable creds (admin/MCP), then LAN-only DB secrets.
