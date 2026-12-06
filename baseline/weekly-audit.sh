#!/bin/sh
# The scheduler supplies its PATH and output destination. This command changes no project content.
set -eu
sef_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
exec uv run --python 3.11 --with pyyaml python "$sef_root/sef" audit --all --registry "$sef_root/registry.toml"
