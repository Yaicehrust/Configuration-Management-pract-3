#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
python -m src.assembler examples/all_commands.yaml --test
