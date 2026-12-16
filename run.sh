#!/usr/bin/env bash
set -e
python -m src.assembler examples/task_main.yaml -o output/task_main.bin
python -m src.interpreter output/task_main.bin --dump output/task_main_memory.csv --start 1024 --end 1104
