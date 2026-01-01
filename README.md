# NBA Season Predictor

This repository contains a minimal pipeline and a small Streamlit app to train and test a player-level season statistics predictor (points/rebounds/assists). It uses the CSVs you already have in `Data/archive/`.

Quick steps

1. Create a Python virtual environment and install requirements:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1   # PowerShell
   pip install -r requirements.txt
   ```

2. Train a model (this will read your CSVs from `Data/archive/` and create `models/model.pkl`):

   ```powershell
   python -m src.train --data-dir Data/archive --out-dir models
   ```

3. Run the Streamlit app:

   ```powershell
   streamlit run app/streamlit_app.py
   ```

Notes
- The training script reads `PlayerStatistics.csv`, `Players.csv`, and `TeamStatistics.csv`. `PlayerStatistics.csv` can be large; the loader reads it in chunks so it should work on modest machines.
- The UI lets you search for a player, inspect their recent season stats, and run predictions for the next season.

If you want a fuller model or nicer UX, tell me which targets you'd like to prioritize and I can iterate (more features, hyperparameter tuning, nicer visuals).

Quick static demo (no Python required)
----------------------------------
If you don't want to install Python right now, you can preview a static demo frontend that uses sample predictions.

- Open `app/demo.html` in your browser (double-click or File -> Open). It will load `app/demo_data.json` locally and display a small UI with sample players and predicted stats.

This is a non-interactive demo (predictions are embedded in `demo_data.json`) intended so you can see the front-end look immediately.

Run the full Streamlit app (one-command)
--------------------------------------
If you want to run the interactive Streamlit app locally (it will start a small web server on localhost), there's a helper PowerShell script that does everything for you:

1. Make sure Python 3.10+ is installed and on PATH.
2. From the repository root run (PowerShell):

```powershell
.\run_server.ps1
```

What the script does:
- Creates a `.venv` virtual environment if missing.
- Installs dependencies from `requirements.txt`.
- If no trained model exists, it will create a demo model (`models/model.pkl`) so the app shows sample predictions immediately.
- Starts the Streamlit server (the app will be available at a localhost URL printed in the terminal, e.g. http://localhost:8501).

Advanced usage:
- To explicitly create the demo model before starting the server:

```powershell
.\run_server.ps1 -createDemoModel
```

- To train a real model from your CSVs (this will take longer):

```powershell
.\run_server.ps1 -trainModel
```

Notes
- The Streamlit app will fall back to `app/demo_data.json`/demo model if no trained model is present so you can preview behavior immediately. If you later train a model, place `models/model.pkl` in the `models/` folder and restart the server.

---

## 🏀 NBA Vision v3.1 - Working State

**Last verified working:** January 1, 2026

**Quick Start (Modern Frontend + API):**
```powershell
# Terminal 1 - Backend
cd C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning
.venv\Scripts\Activate.ps1
uvicorn api.main:app --host 127.0.0.1 --port 8000

# Terminal 2 - Frontend  
cd C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning\frontend
pnpm run dev
```

**Then open:** http://localhost:3000

**Features working:**
- ✅ Star players (LeBron, Curry, Durant, etc.) appear at the top
- ✅ Players sorted by average PPG (highest scorers first)
- ✅ Position filters (Guards, Forwards, Centers)
- ✅ Player cards with stats and predictions
- ✅ ML model predictions for PTS/REB/AST

**Git commit:** `243d0e9` - "NBA Vision v3.1 - Full working state with star players sorted by PPG"

---
*If something breaks, run `git checkout 243d0e9` to restore this exact working state.*

---
**josh was here** 🏀 - January 1, 2026

