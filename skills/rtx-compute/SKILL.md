---
name: rtx-compute
description: Direct control of the LAN RTX 6000 Pro GPU workstation (96GB Blackwell) from any project — SSH shell, wake-on-LAN, and the key-authenticated lane-manager API for GPU service lifecycle. Trigger: /rtx-compute
---

# rtx-compute — the LAN GPU box as a callable resource

One physical machine: Windows host `EzePimpin` (192.168.1.83) with WSL2
Ubuntu-24.04, RTX 6000 Pro Blackwell 96GB. Treat it like a private RunPod.

## Reach it
- **Shell**: `ssh polymath-rtx '<cmd>'` — alias in `~/.ssh/config`
  (192.168.1.83:2222 → WSL:22, user `kingsley`, key
  `~/.ssh/polymath_rtx_ed25519`, host key pinned
  SHA256:/9MF/hFo0X16n+yXD/FoNSt6COBHdiAAMhO9gT+Xe8Y). Key-only,
  firewall admits only the Mac (192.168.1.84).
- **Wake**: magic packet to MAC BC-FC-E7-E8-74-C1 (ports 9/7). Sleep→wake
  is fully autonomous; a cold shutdown needs one human login.
- **Lane manager API** (`http://192.168.1.83:8085`, header `X-Api-Key`,
  key in Mac env `RTX_LANE_MANAGER_API_KEY`):
  - `GET/POST /up /down` — vLLM lane (OpenAI-compatible :8000/v1 when up)
  - `GET /worker/status`, `POST /worker/up?scale=N`, `/worker/scale`, `/worker/down`
  - `GET /sidecar/status`, `POST /sidecar/scale?replicas=N` (1..6, RAM guard)
  - `POST /ops/nfs-remount` — recover stale NFS docker volumes
- **GPU telemetry**: `ssh polymath-rtx '/usr/lib/wsl/lib/nvidia-smi'`

## Standing services
- GLiNER-Relex CUDA sidecars :8737-8740 (frozen release
  relex-large-cuda-sidecar-v1; systemd; replicas NOT boot-persistent —
  re-scale after reboot). ~21 windows/s per replica, ~6GB VRAM each.
- Embedder container (GPU). Ingest-worker containers (24GB RAM each,
  compose at `~/polymath-worker/docker-compose.rtx-worker.yml`).
- vLLM lane (lifecycle-managed, config under `E:\AIStack\Services\`).

## Rules
- Capacity/lifecycle → the API. Diagnostics/env/rebuilds → SSH. Never
  route operations through a human or an agent relay.
- Never park credentials on the NFS share; installed-then-deleted only.
- After reboot: everything self-starts on login; desktop "Polymath
  Spin-Up" verifies. Idle → box sleeps; WoL wakes it.
