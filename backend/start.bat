@echo off
set PATH=C:\ffmpeg\ffmpeg-8.1.2-essentials_build\bin;%PATH%
cd /d "c:\Users\decsters\Downloads\Telegram Desktop\backend"
.\venv\Scripts\python.exe -m uvicorn src.main:app --host 127.0.0.1 --port 8000
