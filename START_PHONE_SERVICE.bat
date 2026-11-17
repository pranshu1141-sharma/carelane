@echo off
cd /d "%~dp0"
echo Carelane phone service: use your computer's Wi-Fi IPv4 address with port 8002.
echo Example server address in Android Connection settings: http://192.168.1.10:8002
echo Keep this window open while using the phone app on the same trusted network.
ipconfig
".venv\Scripts\python.exe" -m uvicorn healthcare_ml.patient_api:app --host 0.0.0.0 --port 8002
pause
