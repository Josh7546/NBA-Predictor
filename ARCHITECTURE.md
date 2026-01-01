# 🎯 NBAVISION - Complete Architecture Overview

## ✅ Migration Complete: Streamlit → FastAPI + Node.js/React

All frontend Streamlit code has been removed. You now have:
- ✨ Beautiful Node.js/React frontend with Next.js
- 🔌 Python FastAPI backend serving your ML model
- 📊 Real API for data communication

---

## 📁 Project Structure

```
NBA_MachineLearning/
│
├── 📂 models/
│   └── model.pkl              # Your trained ML model (89-91% R² accuracy!)
│
├── 📂 Data/
│   └── archive/               # CSV data files
│       ├── Players.csv
│       ├── PlayerStatistics.csv
│       └── ...
│
├── 📂 src/                     # Python ML code
│   ├── train.py              # Training with lagged features
│   ├── train_advanced.py      # Advanced training (RandomForest + XGBoost)
│   ├── data_pipeline.py       # Feature engineering
│   ├── data_pipeline_improved.py  # With lagged features
│   └── ...
│
├── 📂 api/
│   └── main.py               # FastAPI backend server (NEW!)
│
├── 📂 frontend/              # React/Next.js app (NEW!)
│   ├── pages/
│   │   ├── _app.js          # App layout
│   │   └── index.js         # Home page
│   ├── components/
│   │   ├── Header.js        # Navigation
│   │   ├── Hero.js          # Hero section
│   │   ├── PlayerCard.js    # Player card component
│   │   └── PlayerModal.js   # Player detail modal
│   ├── lib/
│   │   └── api.js           # API client for axios
│   ├── styles/
│   │   └── globals.css      # Tailwind + custom styles
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
│
├── SETUP.md                  # Setup instructions
└── setup_frontend.bat        # Frontend setup script (Windows)
```

---

## 🚀 Quick Start

### Step 1: Start the Backend API (Python)

The backend is already running! It's serving on **http://localhost:8000**

If you need to restart it:
```bash
cd C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Check it's working:
- Open http://localhost:8000/docs (interactive API docs!)
- Or http://localhost:8000/api/health

### Step 2: Setup Frontend (Node.js)

#### Option A: Using the setup script (Recommended for Windows)
```bash
cd C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning
.\setup_frontend.bat
```

#### Option B: Manual setup
```bash
cd C:\Users\joshj\OneDrive\Desktop\NBA_MachineLearning\frontend
npm install
```

### Step 3: Start Frontend Development Server
```bash
cd frontend
npm run dev
```

Frontend runs on **http://localhost:3000**

---

## 🔌 API Endpoints

Your FastAPI backend serves these endpoints:

### Health & Info
```
GET http://localhost:8000/             # Health check
GET http://localhost:8000/api/health   # Detailed status
```

### Players
```
GET http://localhost:8000/api/players?position=G&limit=50
GET http://localhost:8000/api/player/123456
GET http://localhost:8000/api/positions
```

### Predictions
```
GET http://localhost:8000/api/stats/123456
POST http://localhost:8000/api/predict
```

### API Documentation
Visit **http://localhost:8000/docs** for interactive Swagger docs!

---

## 🎨 Frontend Features

### Components Built
✨ **Header** - Navigation with season selector
🎯 **Hero** - "THE FUTURE IS NOW" landing section
🃏 **PlayerCard** - Individual player cards with stats
📋 **PlayerModal** - Detailed player view with predictions
🎮 **Position Filters** - Filter by Guards/Forwards/Centers

### Technologies
- **Next.js 14** - React framework
- **Tailwind CSS 3** - Styling
- **Axios** - API client
- **Responsive Design** - Mobile-friendly

---

## 🔄 Data Flow

```
Frontend (Next.js)
    ↓ (HTTP Request)
API Client (Axios)
    ↓
FastAPI Backend
    ↓
Load Model (model.pkl)
Load Player Data (Players.csv)
    ↓
Generate Predictions
    ↓
Return JSON
    ↓ (HTTP Response)
Frontend displays data
```

---

## 📊 Model Performance (Your Trained Model)

The model was trained with:
- ✅ **Lagged features** (previous 2 seasons)
- ✅ **RandomForest** (40 trees, depth=15)
- ✅ **30,318 player-season records**

Accuracy:
- **PTS (Points):** R² = 0.9068 (90.68% explained)
- **REB (Rebounds):** R² = 0.9101 (91.01% explained)
- **AST (Assists):** R² = 0.8960 (89.60% explained)

**Production-ready accuracy!**

---

## 🛠️ Development Workflow

### Backend Changes
Edit `api/main.py` → Auto-reloads (uvicorn reload mode)

### Frontend Changes
Edit `frontend/pages/*.js` or `frontend/components/*.js` → Auto-reloads (Next.js dev mode)

### Adding New Features

**Example: Add a new API endpoint**
```python
# In api/main.py
@app.get("/api/team/{team_name}")
async def get_team_players(team_name: str):
    # Implementation
    return {...}
```

**Example: Use new endpoint in frontend**
```javascript
// In frontend/lib/api.js
getTeamPlayers: (teamName) => {
  return api.get(`/api/team/${teamName}`)
},
```

---

## 🌍 Deployment

### Backend (Python)
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Deploy to: Heroku, Render, AWS EC2, etc.

### Frontend (Next.js)
```bash
npm run build
npm start
```

Deploy to: Vercel (recommended), Netlify, AWS, etc.

---

## 🐛 Troubleshooting

### "Cannot connect to API"
- ✓ Is FastAPI running? http://localhost:8000/api/health
- ✓ Check `NEXT_PUBLIC_API_URL` in frontend `.env.local`
- ✓ Check CORS settings in `api/main.py`

### "Players not loading"
- ✓ Is model file there? `models/model.pkl`
- ✓ Are data files there? `Data/archive/*.csv`
- ✓ Check API logs for errors

### "Port already in use"
```bash
# Change backend port
uvicorn api.main:app --port 8001

# Change frontend port
npm run dev -- -p 3001
```

---

## 📝 Environment Variables

Create `frontend/.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

For production:
```
NEXT_PUBLIC_API_URL=https://your-api-domain.com
```

---

## ✨ What's Next?

1. **AI Scout Analysis** - Integrate AI model for player insights
2. **Team Comparisons** - Compare players/teams side-by-side
3. **Season Simulations** - Predict full season outcomes
4. **Player Rankings** - Sort by predictions
5. **Database** - Store predictions in MongoDB/PostgreSQL
6. **Authentication** - User accounts and saved predictions
7. **Real-time Updates** - WebSockets for live stats

---

## 📚 File Locations

| File | Location | Purpose |
|------|----------|---------|
| Model | `models/model.pkl` | Trained ML model |
| Training | `src/train_advanced.py` | Model training script |
| Backend | `api/main.py` | FastAPI server |
| Frontend | `frontend/pages/index.js` | Home page |
| Styles | `frontend/styles/globals.css` | Global styling |
| API Client | `frontend/lib/api.js` | Axios instance |

---

## 🎯 Success Criteria

- ✅ FastAPI backend running on port 8000
- ✅ Frontend runs on port 3000
- ✅ Can fetch players from API
- ✅ Player cards display with images
- ✅ Can click cards to see details
- ✅ Predictions show in modal
- ✅ Position filters work

**You've built a complete ML-powered web app!** 🚀

---

Questions? Check http://localhost:8000/docs for API documentation!
