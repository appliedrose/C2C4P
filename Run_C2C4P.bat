@echo off
setlocal

set SCRIPT=CSV2CiscoCLI4Ports.py
set TARGET=

if exist "testports.csv" (
    set TARGET=testports.csv
) else if exist "ports.csv" (
    set TARGET=ports.csv
) else (
    for %%f in (*.csv) do (
        if not defined TARGET set TARGET=%%f
    )
)

if not defined TARGET (
    echo No CSV file found in this folder.
    pause
    exit /b 1
)

echo Using file: %TARGET%
python "%SCRIPT%" "%TARGET%"
pause