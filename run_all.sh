#!/usr/bin/env bash
set -e
for name in task_main task_variant_1 task_variant_2 task_variant_3; do
    python -m src.assembler "examples/${name}.yaml" -o "output/${name}.bin"
    python -m src.interpreter "output/${name}.bin" \
        --dump "output/${name}_memory.csv" --start 1024 --end 1104
done
