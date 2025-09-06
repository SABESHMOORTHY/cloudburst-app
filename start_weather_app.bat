@echo off
echo Starting Clean Weather Application...
echo.

REM Try different Python commands
python weather_app.py
if errorlevel 1 (
    py weather_app.py
    if errorlevel 1 (
        python3 weather_app.py
        if errorlevel 1 (
            echo Error: Python not found in PATH
            echo Please run weather_app.py manually using your Python interpreter
            pause
        )
    )
)
