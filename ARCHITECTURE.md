# 🎯 NBA Vision - Technical Architecture

## Overview

NBA Vision is a full-stack machine learning application for NBA player statistics prediction and team matchup simulation. It combines:

- **Python FastAPI backend** serving ML predictions
- **Next.js React frontend** with modern UI components
- **Two ML models**: Player stats predictor + Team matchup predictor

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│                   Next.js 16 + TypeScript                   │
│                                                              │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐          │
│  │  Home    │  │   Matchup    │  │   Standings   │          │
│  │ Players  │  │  Simulator   │  │   (Live)      │          │
│  └────┬─────┘  └──────┬───────┘  └───────┬───────┘          │
└───────┼────────────────┼─────────────────┼──────────────────┘
        │                │                 │
        ▼                ▼                 ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                           │
│                    (api/main.py)                            │
│                                                              │
│  ┌─────────────┐  ┌────────────────┐  ┌─────────────┐       │
│  │ /api/players│  │/api/predict-   │  │/api/standings│      │
│  │ /api/stats  │  │    matchup     │  │   (NBA.com) │       │
│  └──────┬──────┘  └───────┬────────┘  └─────────────┘       │
│         │                 │                                  │
│         ▼                 ▼                                  │
│  ┌─────────────┐  ┌────────────────┐                        │
│  │ model.pkl   │  │matchup_model   │                        │
│  │ (Player)    │  │    .pkl        │                        │
│  └─────────────┘  └────────────────┘                        │
└─────────────────────────────────────────────────────────────┘
        │                 │
        ▼                 ▼
┌─────────────────────────────────────────────────────────────┐
│                    Training Pipeline                         │
│                                                              │
│  ┌───────────────────┐  ┌───────────────────────┐           │
│  │ train_advanced.py │  │   train_matchup.py    │           │
│  │ (Player Model)    │  │   (Matchup Model)     │           │
│  └─────────┬─────────┘  └───────────┬───────────┘           │
│            │                        │                        │
│            ▼                        ▼                        │
│  ┌─────────────────────────────────────────────────────────┐│
│  │                   Data Pipeline                          ││
│  │           data_pipeline.py / data_pipeline_improved.py   ││
│  └─────────────────────────────────────────────────────────┘│
│                             │                                │
│                             ▼                                │
│  ┌─────────────────────────────────────────────────────────┐│
│  │                 Data/archive/ (CSV)                      ││
│  │  Players.csv │ PlayerStatistics.csv │ Games.csv │ ...   ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
NBA_MachineLearning/
│
├── api/
│   └── main.py                 # FastAPI backend server (~460 lines)
│                               # - Player endpoints (/api/players, /api/stats)
│                               # - Matchup endpoints (/api/predict-matchup)
│                               # - Standings endpoint (/api/standings)
│                               # - Health checks
│
├── models/
│   ├── model.pkl               # Player prediction model (GradientBoosting)
│   └── matchup_model.pkl       # Team matchup model (Classifier + Regressor)
│
├── src/
│   ├── train_advanced.py       # Player model training
│   ├── train_matchup.py        # Matchup model training (NEW)
│   ├── train.py                # Basic training script
│   ├── data_pipeline.py        # Core feature engineering
│   └── data_pipeline_improved.py # Enhanced pipeline with lagged features
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx            # Home - Player cards grid
│   │   ├── matchup/page.tsx    # Matchup simulator
│   │   └── standings/page.tsx  # Live NBA standings
│   │
│   ├── components/
│   │   ├── header.tsx          # Navigation header
│   │   ├── player-card.tsx     # Player card component
│   │   ├── player-modal.tsx    # Detailed player view
│   │   └── ui/                 # shadcn/ui components
│   │
│   ├── hooks/
│   │   └── use-players.ts      # Players data hook
│   │
│   └── lib/
│       ├── api.ts              # API client
│       ├── types.ts            # TypeScript types
│       └── utils.ts            # Utilities
│
└── Data/archive/
    ├── Players.csv             # 6,681 NBA players
    ├── PlayerStatistics.csv    # Player season statistics
    ├── Games.csv               # 72,000+ historical games
    ├── TeamStatistics.csv      # 144,000+ team performance records
    └── LeagueSchedule*.csv     # Future game schedules
```

---

## Machine Learning Models

### 1. Player Prediction Model (`model.pkl`)

**Purpose:** Predict next-season PTS, REB, AST for individual players

**Algorithm:** GradientBoostingRegressor with Huber loss

**Features (13 total):**
- `curr_pts`, `curr_reb`, `curr_ast` — Current season stats
- `age` — Player age
- `position` — Encoded position (G/F/C)
- `experience` — Years in league
- `games_played` — Games in current season
- `minutes_per_game` — Playing time
- `field_goal_pct` — Shooting efficiency
- `lag1_*`, `lag2_*` — Previous season stats (if available)

**Training Data:** 30,318 player-season records

**Performance:**
| Target | R² Score |
|--------|----------|
| PTS | 0.91 |
| REB | 0.91 |
| AST | 0.90 |

---

### 2. Matchup Prediction Model (`matchup_model.pkl`)

**Purpose:** Predict game outcomes between any two NBA teams

**Algorithm:** 
- Win predictor: GradientBoostingClassifier
- Score predictor: GradientBoostingRegressor

**Features (20 total):**
- Rolling 10-game averages for each team:
  - Points scored/allowed
  - Field goal percentage
  - 3-point percentage
  - Rebounds, assists, steals, blocks
- Head-to-head historical record
- Home/away indicators
- Offensive/defensive ratings

**Training Data:** 14,849 historical games (34 teams, 876 H2H matchups)

**Performance:**
| Metric | Value |
|--------|-------|
| Accuracy | 75.7% |
| ROC AUC | 0.826 |
| Score MAE | 8.96 points |

---

## API Endpoints

### Player Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/players` | GET | List players with optional filters |
| `/api/stats/{id}` | GET | Get ML predictions for a player |
| `/api/positions` | GET | List available positions |

**Query Parameters for /api/players:**
- `position` — Filter by position (G, F, C)
- `limit` — Max results (default: 100)

---

### Matchup Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/teams` | GET | List all 30 NBA teams |
| `/api/predict-matchup` | POST | Predict game outcome |

**POST /api/predict-matchup:**
```json
{
  "homeTeam": "Los Angeles Lakers",
  "awayTeam": "Boston Celtics"
}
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

### Live Data Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/standings` | GET | Current NBA standings from NBA.com |

---

## Data Flow

### Player Predictions

```
1. User clicks player card
2. Frontend calls GET /api/stats/{playerId}
3. Backend loads player data from CSV
4. Backend runs model.pkl prediction
5. Returns { pts, reb, ast } projections
6. Frontend displays in modal
```

### Matchup Predictions

```
1. User selects two teams
2. Frontend calls POST /api/predict-matchup
3. Backend loads matchup_model.pkl
4. Model computes:
   - Team feature vectors (rolling averages)
   - Head-to-head history lookup
   - Win probability & score prediction
5. Returns winner, probability, scores
6. Frontend displays simulation result
```

---

## Development

### Backend Development

```powershell
# Activate venv
.venv\Scripts\Activate.ps1

# Run with hot reload
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend Development

```powershell
cd frontend
pnpm run dev
```

### Re-training Models

```powershell
# Player model
python -m src.train_advanced --data-dir Data/archive --out-dir models

# Matchup model
python -m src.train_matchup
```

---

## Dependencies

### Python (requirements.txt)
- fastapi, uvicorn — Web framework
- scikit-learn — ML models
- pandas, numpy — Data processing
- nba_api — Live NBA data
- joblib — Model serialization

### Node.js (frontend/package.json)
- next — React framework
- typescript — Type safety
- tailwindcss — Styling
- @radix-ui — UI primitives
- lucide-react — Icons

---

## Key Files

| File | Lines | Purpose |
|------|-------|---------|
| api/main.py | ~460 | FastAPI server with all endpoints |
| src/train_matchup.py | ~280 | Matchup model training |
| src/train_advanced.py | ~350 | Player model training |
| src/data_pipeline.py | ~160 | Feature engineering |
| frontend/app/matchup/page.tsx | ~600 | Matchup simulator UI |
| frontend/hooks/use-players.ts | ~120 | Player data hook |

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 3.2 | Jan 2026 | Added matchup prediction model |
| 3.1 | Jan 2026 | Star players, sorted by PPG |
| 3.0 | Dec 2025 | Next.js frontend, FastAPI backend |
| 2.0 | Dec 2025 | Streamlit app (deprecated) |
| 1.0 | Nov 2025 | Initial ML pipeline |
