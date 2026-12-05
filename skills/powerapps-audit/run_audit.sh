#!/usr/bin/env bash
# powerapps-audit: lint Power Apps canvas pa.yaml screens.
# usage: run_audit.sh <screens_dir_or_file> [--baseline <dir>] [--ds "Name1,'Name 2'"] [--limit N] [--no-compiler]
#   1 schema     YAML parse, duplicate keys, Microsoft pa.yaml v3.0 schema            (errors fail the run)
#   2 compiler   Microsoft Power Fx compiler: syntax of every formula                 (errors fail the run)
#                --baseline <dir>: also diff compiler bind diagnostics, baseline -> target
#   3 xref       missing controls, cross-screen Select/Reset, variables never set     (errors fail the run)
#   4 scan       Power CAT checklist + redundancy leads
#   5 structure  type conflicts, wrong Reset/Select targets, circular refs, dead controls
#   6 repeats    repeated statements and dead stores inside one formula
#   7 baseline   (with --baseline) JSON-tolerant column reads turned into direct reads; columns newly depended on
#   triage       codes ranked by P(real) from references/calibration.yaml (Bayesian; see references/bayes.md)
# needs python3 with pyyaml + jsonschema; the compiler needs a local dotnet SDK 8+ or Docker.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TARGET=""; BASELINE=""; LIMIT=12; COMPILER=1
while [ $# -gt 0 ]; do
  case "$1" in
    --baseline) BASELINE="$2"; shift 2;;
    --ds) export POWERAPPS_AUDIT_DS="$2"; shift 2;;
    --limit) LIMIT="$2"; shift 2;;
    --no-compiler) COMPILER=0; shift;;
    -h|--help) sed -n '2,15p' "$0"; exit 0;;
    *) TARGET="$1"; shift;;
  esac
done
[ -n "$TARGET" ] && [ -e "$TARGET" ] || { echo "usage: run_audit.sh <screens_dir_or_file> [--baseline dir] [--ds names] [--limit N] [--no-compiler]"; exit 2; }
python3 -c "import yaml, jsonschema" 2>/dev/null || { echo "missing python packages: python3 -m pip install --user pyyaml jsonschema"; exit 2; }
CACHE="${POWERAPPS_AUDIT_CACHE:-$HOME/.cache/powerapps-audit}"
SLUG="$(cd "$(dirname "$TARGET")" && pwd | sed 's#[^A-Za-z0-9]#_#g')_$(basename "$TARGET" | sed 's#[^A-Za-z0-9]#_#g')"
WORK="${POWERAPPS_AUDIT_WORK:-$CACHE/work/$SLUG}"; mkdir -p "$WORK" "$CACHE/src" "$CACHE/nuget"
run_stages() {
  HARD=0
  echo "== 1 schema"; python3 "$HERE/scripts/schema_validate.py" "$TARGET" || HARD=1

  pfx() {  # pfx <in.json> <out.json> <mode>
    local src="$HERE/scripts/pfxcheck"
    if ! cmp -s "$src/Program.cs" "$CACHE/src/Program.cs" || ! cmp -s "$src/pfxcheck.csproj" "$CACHE/src/pfxcheck.csproj" || [ ! -f "$CACHE/bin/pfxcheck.dll" ]; then
      cp "$src/Program.cs" "$src/pfxcheck.csproj" "$CACHE/src/"; rm -f "$CACHE/bin/pfxcheck.dll"
    fi
    if command -v dotnet >/dev/null 2>&1; then
      [ -f "$CACHE/bin/pfxcheck.dll" ] || NUGET_PACKAGES="$CACHE/nuget" dotnet build "$CACHE/src" -c Release -o "$CACHE/bin" >"$CACHE/build.log" 2>&1 || { tail -20 "$CACHE/build.log"; return 3; }
      dotnet "$CACHE/bin/pfxcheck.dll" "$1" "$2" "$3"
    elif command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
      local img=mcr.microsoft.com/dotnet/sdk:8.0
      local run=(docker run --rm -v "$CACHE":/cache -e NUGET_PACKAGES=/cache/nuget -e DOTNET_CLI_TELEMETRY_OPTOUT=1 -e DOTNET_NOLOGO=1)
      [ -f "$CACHE/bin/pfxcheck.dll" ] || "${run[@]}" "$img" sh -c 'dotnet build /cache/src -c Release -o /cache/bin >/cache/build.log 2>&1' || { tail -20 "$CACHE/build.log"; return 3; }
      "${run[@]}" -v "$(dirname "$1")":/work "$img" dotnet /cache/bin/pfxcheck.dll "/work/$(basename "$1")" "/work/$(basename "$2")" "$3"
    else
      return 4
    fi
  }

  echo; echo "== 2 compiler"
  if [ "$COMPILER" = 1 ]; then
    python3 "$HERE/scripts/pfx_extract.py" "$TARGET" "$WORK/in.json" | grep -o "[0-9]* Studio template placeholders skipped" | sed 's/^/  /' 
    if pfx "$WORK/in.json" "$WORK/parse.json" parse; then
      python3 "$HERE/scripts/pfx_report.py" parse "$WORK/in.json" "$WORK/parse.json" || HARD=1
      if [ -n "$BASELINE" ]; then
        mkdir -p "$WORK/base"
        python3 "$HERE/scripts/pfx_extract.py" "$BASELINE" "$WORK/base/in.json" >/dev/null
        pfx "$WORK/base/in.json" "$WORK/base/check.json" check && pfx "$WORK/in.json" "$WORK/check.json" check \
          && python3 "$HERE/scripts/pfx_report.py" diff "$WORK/base/in.json" "$WORK/base/check.json" "$WORK/in.json" "$WORK/check.json"
      fi
    else
      rc=$?; [ $rc = 4 ] && echo "  skipped: no dotnet SDK and no running Docker" || echo "  compiler build/run failed (see $CACHE/build.log)"
    fi
  else
    echo "  skipped (--no-compiler)"
  fi

  echo; echo "== 3 xref"; python3 "$HERE/scripts/xref.py" "$TARGET" || HARD=1
  echo; echo "== 4 scan"; python3 "$HERE/scripts/audit.py" "$TARGET" "$LIMIT"
  echo; echo "== 5 structure"; python3 "$HERE/scripts/structure.py" "$TARGET"
  echo; echo "== 6 repeats"; python3 "$HERE/scripts/repeats.py" "$TARGET"
  if [ -n "$BASELINE" ]; then echo; echo "== 7 baseline"; python3 "$HERE/scripts/baseline_diff.py" "$BASELINE" "$TARGET"; fi
  return $HARD
}

set -o pipefail
run_stages 2>&1 | tee "$WORK/audit.txt"; HARD=$?
echo; echo "== triage"; python3 "$HERE/scripts/calibrate.py" triage "$WORK/audit.txt"
echo; [ $HARD = 0 ] && echo "RESULT: no hard errors (stages 1-3). Work through the leads in the triage order above; references/findings.md explains each code." \
                     || echo "RESULT: hard errors found in stages 1-3. Fix those first."
exit $HARD
