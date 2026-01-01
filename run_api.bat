@echo off
cd /d "C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning"
"C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning\.venv\Scripts\python.exe" -m uvicorn api.main:app --host 0.0.0.0 --port 8000
