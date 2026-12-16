@echo off
for %%F in (task_main task_variant_1 task_variant_2 task_variant_3) do (
    python -m src.assembler examples/%%F.yaml -o output/%%F.bin
    if errorlevel 1 exit /b 1
    python -m src.interpreter output/%%F.bin --dump output/%%F_memory.csv --start 1024 --end 1104
    if errorlevel 1 exit /b 1
)
