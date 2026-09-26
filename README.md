# NBA Predictor

Full-stack machine learning application for player-statistic forecasting and team matchup prediction. The system combines a Python FastAPI service, a Next.js and TypeScript frontend, Scikit-learn models, and CSV-based historical data pipelines.

## Machine Learning Models

The project exposes two Gradient Boosting model workflows. The evaluation values below are the current project benchmarks and are reported on held-out test data.

### Player Prediction Model

`model.pkl` contains three `GradientBoostingRegressor` models using Huber loss to forecast next-season points, rebounds, and assists.

| Measure | Value |
| --- | --- |
| Features | 13 engineered features |
| Training records | 30,318 player-season records |
| Targets | PTS, REB, AST |
| R2 score | 0.90-0.91 by target |

Features include current production, minutes, games played, age, distance from position-specific peak age, recent scoring trend, position indicators, and an above-20-points indicator. Features are standardized with `StandardScaler` before training.

### Team Matchup Model

`matchup_model.pkl` combines a `GradientBoostingClassifier` for the home-team win probability with a `GradientBoostingRegressor` for score differential.

| Measure | Value |
| --- | --- |
| Features | 20 engineered team and matchup features |
| Training records | 14,849 historical games |
| Accuracy | 75.7% |
| ROC AUC | 0.826 |
| Score MAE | 8.96 points |

Features include rolling team performance, offensive and defensive ratings, shooting efficiency, rebounds, assists, turnovers, recent win percentage, point differentials, and head-to-head history.

## Overview

The application provides three frontend workflows:

- Player browsing with position filtering and model-backed player projections.
- Team matchup simulation with win probabilities, predicted scores, and score differential.
- Live conference standings sourced through `nba_api`.

The backend loads model artifacts and CSV data at startup, caches live player statistics for one hour, and serves an OpenAPI document through FastAPI.

## Architecture

```text
Next.js 16 / React 19 / TypeScript frontend
                |
                v
FastAPI application in api/main.py
       |                    |
       v                    v
Player model            Matchup model
model.pkl               matchup_model.pkl
       |                    |
       +----------+---------+
                  v
     Data/archive CSV datasets
```

## Quick Start

### Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- pnpm or npm
- Git

### Clone and install the backend

```powershell
git clone https://github.com/Josh7546/NBA-Predictor.git
cd NBA-Predictor

python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
pip install fastapi uvicorn nba_api
```

On Linux or macOS, activate the environment with `source .venv/bin/activate`.

### Generate model artifacts

The trained `.pkl` files are local artifacts and are excluded from Git. Generate them before starting the API:

```powershell
python -m src.train_advanced
python -m src.train_matchup
```

Both commands read from `Data/archive/` and write to `models/`.

### Start the API

```powershell
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

The API is available at `http://127.0.0.1:8000`. Interactive OpenAPI documentation is available at `http://127.0.0.1:8000/docs`.

### Start the frontend

In a second terminal:

```powershell
cd frontend
pnpm install
pnpm run dev
```

Use `npm install` and `npm run dev` if pnpm is unavailable. The frontend runs at `http://localhost:3000`.

## API Reference

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Basic service response |
| GET | `/api/health` | Reports loaded models and datasets |
| GET | `/api/players` | Lists players; supports `position` and `limit` query parameters |
| GET | `/api/player/{player_id}` | Returns player metadata |
| GET | `/api/stats/{player_id}` | Fetches live career data and returns player projections |
| GET | `/api/teams` | Lists NBA teams and conference assignments |
| POST | `/api/predict-matchup` | Predicts a matchup using `home_team` and `away_team` query parameters |
| GET | `/api/standings` | Returns live Eastern and Western conference standings |
| GET | `/api/recent-games` | Returns recent games; supports a bounded `limit` parameter |

Example matchup request:

```bash
curl -X POST "http://127.0.0.1:8000/api/predict-matchup?home_team=Los%20Angeles%20Lakers&away_team=Boston%20Celtics"
```

The matchup response includes `homeTeam`, `awayTeam`, `homeScore`, `awayScore`, `winner`, `winProbability`, `homeWinProbability`, `awayWinProbability`, `scoreDifferential`, and `h2hHistoricalRate`.

## Project Structure

```text
NBA-Predictor/
├── api/
│   └── main.py                 # FastAPI application and API routes
├── Data/archive/               # Source CSV datasets
│   ├── Games.csv
│   ├── LeagueSchedule24_25.csv
│   ├── LeagueSchedule25_26.csv
│   ├── Players.csv
│   ├── PlayerStatistics.csv
│   ├── TeamHistories.csv
│   └── TeamStatistics.csv
├── frontend/
│   ├── app/                    # Next.js App Router pages and proxy route
│   ├── components/             # Application and UI components
│   ├── hooks/                  # React data hooks
│   └── lib/                    # API client, types, and utilities
├── models/                     # Locally generated model artifacts
├── src/
│   ├── data_pipeline.py        # Feature preparation
│   ├── data_pipeline_improved.py
│   ├── evaluate_model.py       # Model evaluation utilities
│   ├── predictor.py             # Player prediction wrapper
│   ├── train_advanced.py        # Player model training
│   └── train_matchup.py         # Matchup model training
├── requirements.txt
└── ARCHITECTURE.md
```

## Training and Development

Retrain the player model with:

```powershell
python -m src.train_advanced
```

Retrain the matchup model with:

```powershell
python -m src.train_matchup
```

Run the frontend production build with:

```powershell
cd frontend
pnpm run build
pnpm start
```

## Technology Stack

- **Backend:** Python, FastAPI, Uvicorn, Pandas, NumPy, Scikit-learn, Joblib, and `nba_api`
- **Frontend:** Next.js 16, React 19, TypeScript, Tailwind CSS, and Radix UI-based components
- **Modeling:** Gradient Boosting regression and classification with standardized feature matrices
- **Data:** Historical player, team, game, and schedule CSV datasets