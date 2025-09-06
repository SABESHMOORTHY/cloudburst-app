@echo off
echo 🌍 Starting Module 1 - Location Access...
echo 📍 Real-Time Weather & Cloudburst Detection System
echo.

REM Try different Python commands
python module1_location.py
if errorlevel 1 (
    py module1_location.py
    if errorlevel 1 (
        python3 module1_location.py
        if errorlevel 1 (
            echo ❌ Error: Python not found in PATH
            echo 💡 Please install Python or run module1_location.py manually
            echo 🌐 Alternative: Use existing weather_app.py on port 5001
            pause
        )
    )
)
