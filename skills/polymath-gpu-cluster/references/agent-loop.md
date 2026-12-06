# The autonomous throughput loop (agent-driven, no human)

Precondition (one-time, human): the RTX box is set up per runbook §A/§B/§D and
its build is recorded in `qualified_releases`, its MAC stored on the routing
doc. After that, an agent with a write-scoped MCP key runs this whole cycle
unattended.

```
1. SENSE      polymath_extraction_engine()
              → reachable? which device? busy? release pin?

2. WAKE       if unreachable and you have work:
              polymath_wake_extraction_engine()      # WoL, polls to healthy
              → on resume, WSL + systemd sidecar + Docker + the worker node
                all come back on their own. Wait until healthy=true.

3. ROUTE      polymath_set_extraction_engine("http://192.168.1.83:8737")
              → refused unless the release is pin-verified AND qualified.
                (Already production? this is a no-op; skip.)

4. (optional) polymath_set_engine_throughput(vram_budget_gb=60)   # batched builds only

5. INGEST     polymath_plan_ingestion / create_corpus / upload_document
              → then poll polymath_get_ingest_status until terminal.
                Failures park failed_recoverable and auto-resume — not fatal.

6. VERIFY     polymath_verify_ingestion(doc_id)   # MANDATORY gate
              → require safe_claims present AND vector_conservation.holds == true
                before claiming any document is query-ready.

7. RELEASE    when done, optionally route back to the MPS sidecar so the RTX
              box can idle; the Windows idle timer puts it to Sleep.
              Next cycle re-wakes it. RunPod economics, zero cloud, zero bill.
```

## What the agent must NOT assume
- A **full shutdown** of the RTX box is NOT recoverable by WoL alone — it needs
  one human login (WSL is per-session). Only *Sleep* round-trips autonomously.
  If wake times out, surface "needs a human login on the RTX box", don't retry
  forever.
- Routing to a NEW device/build is gated: the agent can route to a *qualified*
  release, never self-qualify. Qualification (battery + digest + record) is an
  ops act a human authorizes.
- Throughput knob does nothing on the serial v1 build (returns
  engine_unsupported) — that's expected, not an error.

## Failure signatures the agent should recognize
- `set_extraction_engine` → "release-pin mismatch": the box is serving a
  different/patched model. Do NOT force; report.
- `set_extraction_engine` → "not production-qualified": correct — run the
  battery first (human-authorized), then retry.
- ingest items stuck `failed_recoverable` with "file not found": the RTX
  worker's NFS mount dropped. It self-heals on remount; surface it.
