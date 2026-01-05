# 🏀 NBA Vision

> **Machine Learning-powered NBA player predictions and team matchup simulations**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🌟 Features

### Player Predictions
- **ML-powered stats forecasting** — Predict PTS, REB, AST for any NBA player
- **Current NBA stars** — Features LeBron, Curry, Durant, Giannis and 100+ active players
- **Intelligent sorting** — Players ranked by average PPG for easy discovery
- **Position filtering** — Filter by Guards, Forwards, or Centers

### Team Matchup Simulator
- **Head-to-head predictions** — Simulate any matchup between 30 NBA teams
- **Win probability** — ML model predicts winner with 75.7% accuracy
- **Score predictions** — Projected final scores with ±8.96 point accuracy
- **Historical context** — Model trained on 72,000+ historical games

### Live Standings
- **Real-time data** — Current NBA standings pulled from NBA.com
- **Conference views** — Eastern and Western conference breakdowns

---

## 📸 Screenshots

| Player Cards | Matchup Simulator |
|:---:|:---:|
| Player stats with ML predictions | Team vs team predictions |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+** with pip
- **Node.js 18+** with pnpm (or npm)
- **Git**

### 1. Clone & Setup Backend

```powershell
# Clone repository
git clone https://github.com/your-username/NBA_MachineLearning.git
cd NBA_MachineLearning

# Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell
# source .venv/bin/activate    # Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the API Server

```powershell
uvicorn api.main:app --host 127.0.0.1 --port 8000
```

The API is now live at **http://127.0.0.1:8000** — Visit `/docs` for interactive documentation.

### 3. Setup & Run Frontend

```powershell
cd frontend
pnpm install   # or: npm install
pnpm run dev   # or: npm run dev
```

Open **http://localhost:3000** in your browser 🎉

---

## 📁 Project Structure

```
NBA_MachineLearning/
├── api/
│   └── main.py                 # FastAPI backend (all endpoints)
│
├── frontend/                   # Next.js React frontend
│   ├── app/                    # App router pages
│   │   ├── page.tsx            # Home (player cards)
│   │   ├── matchup/page.tsx    # Matchup simulator
│   │   └── standings/page.tsx  # Live standings
│   ├── components/             # UI components
│   ├── hooks/                  # React hooks
│   └── lib/                    # API client & utilities
│
├── models/
│   ├── model.pkl               # Player prediction model
│   └── matchup_model.pkl       # Team matchup model
│
├── src/                        # ML training scripts
│   ├── train_advanced.py       # Player model training
│   ├── train_matchup.py        # Matchup model training
│   └── data_pipeline.py        # Feature engineering
│
└── Data/archive/               # Training data (CSV)
    ├── Players.csv             # 6,681 players
    ├── PlayerStatistics.csv    # Player season stats
    ├── Games.csv               # 72,000+ game results
    └── TeamStatistics.csv      # Team performance data
```

---

## 🔌 API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/players` | GET | List players (supports `?position=G&limit=50`) |
| `/api/stats/{player_id}` | GET | Get ML predictions for a player |
| `/api/teams` | GET | List all 30 NBA teams |
| `/api/predict-matchup` | POST | Predict matchup outcome |
| `/api/standings` | GET | Get current NBA standings |

### Example: Predict a Matchup

```bash
curl -X POST http://127.0.0.1:8000/api/predict-matchup \
  -H "Content-Type: application/json" \
  -d '{"homeTeam": "Los Angeles Lakers", "awayTeam": "Boston Celtics"}'
```

**Response:**
```json
{
  "homeTeam": "Los Angeles Lakers",
  "awayTeam": "Boston Celtics",
  "predictedWinner": "Los Angeles Lakers",
  "homeWinProbability": 0.58,
  "awayWinProbability": 0.42,
  "predictedHomeScore": 112,
  "predictedAwayScore": 108
}
```

---

## 🤖 Machine Learning Models

### Player Prediction Model

| Metric | Value |
|--------|-------|
| Algorithm | Gradient Boosting (Huber loss) |
| Features | 13 (age, position, current stats, etc.) |
| Training Samples | 30,318 player-seasons |
| R² Score | ~0.89-0.91 |

**Targets:** Points (PTS), Rebounds (REB), Assists (AST)

### Matchup Prediction Model

| Metric | Value |
|--------|-------|
| Win Predictor | Gradient Boosting Classifier |
| Score Predictor | Gradient Boosting Regressor |
| Features | 20 (offensive/defensive ratings, H2H history) |
| Training Samples | 14,849 games |
| Accuracy | **75.7%** |
| ROC AUC | **0.826** |
| Score MAE | **8.96 points** |

---

## 🛠️ Training Models

### Re-train Player Model

```powershell
python -m src.train_advanced --data-dir Data/archive --out-dir models
```

### Re-train Matchup Model

```powershell
python -m src.train_matchup
```

---

## 🧪 Development

### Run Backend with Hot Reload

```powershell
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

### Run Frontend with Hot Reload

```powershell
cd frontend
pnpm run dev
```

### Check API Documentation

Visit **http://127.0.0.1:8000/docs** for interactive Swagger UI.

---

## 📦 Tech Stack

**Backend:**
- Python 3.10+
- FastAPI + Uvicorn
- Scikit-learn (ML models)
- Pandas (data processing)
- nba_api (live data)

**Frontend:**
- Next.js 16 (React)
- TypeScript
- Tailwind CSS
- shadcn/ui components

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- NBA data sourced from public APIs and datasets
- Built with ❤️ using modern ML and web technologies

---

**Made by Josh** 🏀

