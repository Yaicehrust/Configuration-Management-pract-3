@echo off
cd /d "%~dp0"
python -m src.assembler examples\all_commands.yaml --test
if errorlevel 1 pause
