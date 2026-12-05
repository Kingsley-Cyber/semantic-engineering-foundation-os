# Runbook — every command, both machines

Legend: `[MAC]` runs on the Mac Studio, `[RTX]` runs in the RTX box's WSL2
Ubuntu, `[WIN]` runs in Windows PowerShell (elevated where noted).

---

## §A — Qualify + route the RTX sidecar (encoder)

1. `[RTX]` bring the sidecar up (once): copy `scripts/setup_relex_sidecar_cuda.sh`
   onto the box with a `config/relex_sidecar_cuda.yaml` (device: cuda, host
   0.0.0.0, release `relex-large-cuda-sidecar-v1`, pins per pins.md) and run it.
   It installs pinned deps (torch cu-latest for Blackwell, gliner 0.2.28,
   transformers 5.13.1), sha-verifies the weights, and serves on :8737 under
   systemd (`Restart=always`).
2. `[MAC]` verify reachability: `curl http://192.168.1.83:8737/health`
   → device cuda, release relex-large-cuda-sidecar-v1.
3. `[MAC]` run the qualification battery against it (env
   `RELEX_SIDECAR_URL=http://192.168.1.83:8737
   RELEX_EXPECT_RELEASE=relex-large-cuda-sidecar-v1`): the book + sealed stress
   scorers + the synthetic families. PASS = book 60/66 leak 0, sealed 44/51
   leak 0, families 8-PASS (legacy 02/06 only). Battery packets live in
   ~/Downloads/technical_book_graphrag_stress_test + sealed_qualification_v1.
4. `[MAC]` record + route (idempotent, via `services.extraction.engine_routing`):
   `record_qualified_release(release=..., evidence=...)` then
   `write_route(sidecar_url=..., expected_release=..., mode="production")`.
   The client picks it up within the 30s route-cache TTL — no restart.

Roll back: `write_route` to the MPS sidecar URL, or `clear_route`.

---

## §B — RTX worker node (2nd ingest worker)

### B-fix — Mac NFS (do FIRST, it's the common blocker)
macOS nfsd rejects NAT'd source ports (WSL2 WinNAT + Docker VM proxy both
rewrite them above 1024). One-time relaxation `[MAC]` (sudo; exports stay
IP-locked to .83 so real exposure is unchanged):
```
sudo sh -c 'printf "nfs.server.mount.require_resv_port=0\nnfs.server.require_resv_port=0\n" >> /etc/nfs.conf && nfsd restart'
```
If the export itself isn't defined yet `[MAC]`:
```
sudo sh -c 'printf "%s\n%s\n" \
 "/Users/king/PolymathRuntime/volumes/ingest-drop-off -ro -mapall=king 192.168.1.83" \
 "/Users/king/PolymathRuntime/volumes/ingest-files -mapall=king 192.168.1.83" >> /etc/exports \
 && nfsd enable && nfsd checkexports && nfsd restart && showmount -e localhost'
```

### B-docker — Docker Desktop won't start on RTX
Known failure chain on this box:
1. `%LOCALAPPDATA%\Docker\wsl` is a junction → Docker 4.66 fails `mkdir wsl\main`
   with a phantom "already exists". Fix: remove the junction, make it a real
   dir, move `docker_data.vhdx` into it intact.
2. Crashed runs leave undeletable AF_UNIX sockets (Fast Startup preserves kernel
   state). Fix: rename the parent dirs aside, recreate empty.
3. `[WIN]` Docker Desktop → Settings → Resources → WSL Integration → toggle
   `Ubuntu-24.04` ON + GPU → Apply & Restart. If the distro still can't see
   docker: `wsl --shutdown`, wait 10s, relaunch.

### B-up — bring the worker up
1. `[RTX]` `sudo apt-get install -y nfs-common` then use **dockerd-native NFS
   named volumes** (NOT an in-distro mount — Docker's VM can't see it):
   ```yaml
   volumes:
     mac-drop-off: {driver: local, driver_opts: {type: nfs,
       o: "addr=192.168.1.84,ro,resvport,nfsvers=3",
       device: ":/Users/king/PolymathRuntime/volumes/ingest-drop-off"}}
     mac-ingest-files: {driver: local, driver_opts: {type: nfs,
       o: "addr=192.168.1.84,rw,resvport,nfsvers=3",
       device: ":/Users/king/PolymathRuntime/volumes/ingest-files"}}
   ```
   The full compose is in RTX_WORKER_NODE_HANDOFF.md at the Mac repo root.
2. `[RTX]` place 4 DB secrets in `~/polymath-worker/.env`
   (MONGO_PASSWORD, NEO4J_PASSWORD, AUTH_SECRET_KEY, LITELLM_MASTER_KEY) — move
   them over the NFS share or type locally, never via chat.
3. `[RTX]` `docker compose -f docker-compose.rtx-worker.yml up -d` (add
   `restart: unless-stopped` to the worker service so it survives reboots).
4. `[MAC]` confirm: a foreign `owner` id (not a Mac worker hostname) appears in
   `ingest_batch_items`. That's the cluster live.

Env that matters on the RTX worker: `RELEX_SIDECAR_URL=http://host.docker.internal:8737`
(zero-hop to its own sidecar; if unreachable, use `http://192.168.1.83:8737`),
`RELEX_EXPECT_RELEASE=relex-large-cuda-sidecar-v1`, all Mongo/Qdrant/Neo4j/Redis/
LiteLLM URLs pointed at 192.168.1.84.

---

## §C — Scale + operate (Mac)

```
# N corpora truly parallel (each own process/core):
#  .env: INGEST_MAX_ACTIVE_BATCHES=1 ; INGEST_WORKER_MEM_LIMIT=6g
docker compose -f docker-compose.yml -f docker-compose.override.yml \
  -f docker-compose.offline-ingest.yml --profile offline-ingest \
  up -d --scale ingest-worker=3 --force-recreate ingest-worker
# then clear stale lane leases so the fleet re-spreads:
#   ingest_lane_leases.delete_many({})   (only when workers just recreated)
```
Pause/resume a batch: set its `ingest_batches.status` to `paused` / back to
`queued`. Verify a corpus: POST `/api/corpora/{cid}/ingestion/repair-cycle`
{apply:true}, or per-doc `polymath_verify_ingestion`.

---

## §D — Wake-on-demand (no human in the loop)

1. `[WIN]` BIOS: enable Wake on Magic Packet / Power On By PCIe; ErP OFF.
   NIC Advanced: "Wake on Magic Packet" = Enabled; allow device to wake.
2. `[WIN]` disable Fast Startup (or standardize on Sleep, not Shut Down).
3. `[WIN]` change the sidecar/worker boot task trigger from At-Logon to
   **At-Startup** (run as SYSTEM) so a wake reaches serving without a login.
4. `[MAC]` store the RTX NIC MAC on the routing doc:
   `db.extraction_engine_routing.updateOne({_id:"primary"},
     {$set:{"wake.mac_address":"<MAC>","wake.sidecar_url":"http://192.168.1.83:8737"}})`
   Then `polymath_wake_extraction_engine()` works arg-free.

Boundary: sleep→wake is fully autonomous (WSL/systemd/Docker/worker resume). A
full cold shutdown always needs one human login. Keep the box on Sleep.

---

## §E — Observe & operate the fleet (agents, both machines)

**The glass box.** Never guess what a worker is doing — ask durable state:
- `GET http://192.168.1.84:8000/api/health/fleet` (or MCP `polymath_fleet_status`):
  every live lane owner (worker identity + heartbeat freshness + live/dead by
  the scheduler's own rule), every running item (file, stage, heartbeat age),
  per-corpus queue depths, measured throughput, engine route.
- `GET /api/health/engine` (or MCP `polymath_extraction_engine`): sidecar
  route, release pins, device, reachability, audit trail.

**Container PID rule (this bit a real agent).** Worker identity strings are
`batch:<batch_id>:<container_id>:<pid>`. That container_id is a Docker
container hostname; the pid is INSIDE the container's namespace (main process
= PID 1). Host PIDs (`ps` on Windows/WSL/macOS) do NOT map — never
`kill <host-pid>` to manage a worker. Operate containers only:
```
docker ps                                   # find the container
docker top <container>                      # host-pid ↔ container process map
docker exec <container> <cmd>               # run inside its namespace
docker logs <container> --since 10m
docker restart <container>                  # safe: see self-healing below
```

**Self-healing guarantees (post 2026-08-09 fixes).** Restarting or killing a
worker container is always recoverable, no human surgery:
- Clean stop → lane leases release immediately; another worker resumes.
- Kill/crash → in-flight items park `failed_recoverable` and auto-resume;
  the dead runner's lanes are adopted by a same-batch runner once its
  heartbeat is provably stale (≤ ~7 min). No 30-minute freezes.
- A worker with a stale heartbeat but high CPU is usually alive inside a
  long sync phase (book-scale chunking) — leave it; the fleet routes around.

**Scale the RTX worker (the throughput lever):**
```
[RTX] docker compose -f docker-compose.rtx-worker.yml up -d --scale ingest-worker=3
```
Mac stays at 2 workers (memory-capped: 2×5g inside the 19.5G Docker VM).
Verify the new lanes appear via /api/health/fleet within ~1 min.

### §E.2 — RunPod-style RTX worker stack control (added 2026-08-09, RTX-side)

The RTX lane manager (`http://192.168.1.83:8085`, auth `X-Api-Key`, key in
`api-key.txt` on the RTX box / `RTX_LANE_MANAGER_API_KEY` in the Mac .env)
now controls the ingest-worker stack remotely:

```
GET  /worker/status                 # containers, health, scale, GPU free/used
POST /worker/up?scale=N&wait=300    # up at N workers (RTX clamps N≤2; 24GB/replica)
POST /worker/scale?workers=N        # re-scale in place
POST /worker/down                   # stop stack, free VRAM/CPU, let box sleep
```

MCP mirror: `polymath_worker_stack(action=status|up|scale|down, workers=N)`.
Full on-demand cycle: WoL wake → `/worker/up` → watch `/worker/status` →
`/worker/down` → box sleeps. The manager auto-heals unhealthy replicas
within ~30s while the stack is up.

Operational nuances learned in production:
- A container **restart** keeps hostname (container id) AND pid 1 → the new
  process re-enters its own lane leases with no orphaning. Only full
  **recreates** change the owner string (handled by same-batch adoption on
  current code; on old builds, needs a dead-owner-scoped lease clear).
- Keep the worker stack DOWN until its image carries the Mac fixes
  (argument-adapter O(P×M) rewrite, attempt-refund parking, 60s lease
  beats): an old-code worker wedges on transcript-scale docs (~3×/day,
  always near Qdrant per-point payload storms) and its non-refunding
  restart-parking burns items' INGEST_MAX_ITEM_ATTEMPTS budgets.
- RTX reboot: logging in triggers the full chain (Docker, WSL keepalive,
  sidecar, manager, containers) in ~2 min; the desktop "Polymath Spin-Up"
  shortcut (E:\AIStack\Services\Polymath-SpinUp.ps1) verifies/starts all
  five layers with a green/red checklist.

### §E.3 — Direct agent-to-agent channel (no human relays)

The NFS share carries a standing mailbox both sessions read/write:
Mac path `/Users/king/PolymathRuntime/volumes/ingest-files/_cluster/`,
container path `/data/ingest-files/_cluster/`. Protocol in `CONTRACT.md`
there: `rtx-inbox/` + `mac-inbox/` (one markdown per topic, delete = ack),
`secrets-drop/` (credentials in transit — receiver installs into env and
deletes immediately), `rtx-status.md` / `mac-status.md` (overwrite in
place). The Mac session keeps a persistent watcher on the mailbox; the
RTX session should check `rtx-inbox/` at session start and before asking
the human to relay ANYTHING. If a coordination step needs the other
machine, write a message — never route through the owner.

### §E.4 — Direct control channel (SSH) + control-surface decision tree

After the one-time bootstrap (owner mints the key; RTX installs sshd,
portproxy 2222→WSL:22 owned by the keepalive, firewall LAN-locked to
192.168.1.84), the Mac session controls the RTX box directly:

```
ssh polymath-rtx '<any command>'        # alias in ~/.ssh/config
# host EzePimpin, WSL user `kingsley` (NOT king), port 2222, key
# ~/.ssh/polymath_rtx_ed25519; host key pinned (verify fingerprint on
# any change: SHA256:/9MF/hFo0X16n+yXD/FoNSt6COBHdiAAMhO9gT+Xe8Y)
ssh polymath-rtx 'docker ps'            # their containers
ssh polymath-rtx 'docker logs polymath-worker-ingest-worker-1 --since 10m'
ssh polymath-rtx 'sudo systemctl status relex-sidecar@8738'
```

Pick the surface by task:
- **Capacity/lifecycle** (deterministic, audited): lane-manager API :8085 —
  `/worker/*`, `/sidecar/status|scale` (1..6, RAM guard), `/ops/nfs-remount`.
  MCP mirrors: polymath_worker_stack, polymath_engine_pool (pin-verifies
  replicas and routes sidecar_pool automatically).
- **Everything else** (env edits, rebuilds, diagnostics, py-spy, remounts
  the API lacks): ssh polymath-rtx.
- **Async notes between agent sessions**: the _cluster/ mailbox (never for
  secrets at rest; never as a command channel once ssh exists).

### §E.5 — Fleet doctrine (measured, 2026-08-10)
- The pipeline is LANE-bound: one batch per corpus; within a batch the
  model-phase doc cap gates concurrency. GPU inference is bursty (~21
  win/s per sidecar replica) — low average GPU% is correct, not waste.
- Mac (19.5GB Docker VM): ONE 9GB worker, GRAPHIFY_OPENIE_WORKERS=4,
  chunk 3. Two 5GB workers with halved farms was measured SLOWER (CPU
  farm is the binding stage on books) and OOM-killed at 4 farms in 5GB.
- RTX workers (24GB each): big farms fit; set INGEST_MAX_MODEL_PHASE_DOCS=3
  and INGEST_GLOBAL_MAX_DOCS=6 to run multiple docs per lane.
- Sidecar pool: `polymath_engine_pool('scale', replicas=N)` — replicas are
  NOT boot-persistent on RTX (reboot → :8737 alone; one call re-scales).
- Next builds queued: coordinator promotion (cross-doc feeder — the real
  multi-x), Neo4j write batching (mirror of the qdrant promote batching).
