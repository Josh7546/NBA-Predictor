# NBAVISION - Node.js Frontend + Python FastAPI Backend

## Setup Instructions

### 1. Python Backend (FastAPI)

Install dependencies (if not already done):
```bash
pip install fastapi uvicorn python-multipart
```

Start the API server:
```bash
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**
- API Docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

### 2. Node.js Frontend (Next.js)

Install Node.js dependencies:
```bash
cd frontend
npm install
```

Start the development server:
```bash
npm run dev
```

The frontend will be available at: **http://localhost:3000**

### 3. Environment Variables

Create a `.env.local` file in the `frontend` directory:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Architecture

```
NBA_MachineLearning/
├── models/
│   └── model.pkl          # Trained ML model
├── Data/
│   └── archive/           # CSV data files
├── src/
│   ├── train.py          # Training script
│   ├── data_pipeline.py
│   └── ...
├── api/
│   └── main.py           # FastAPI backend
└── frontend/             # Next.js React app
    ├── pages/
    ├── components/
    ├── lib/
    └── styles/
```

## API Endpoints

- `GET /` - Health check
- `GET /api/health` - Detailed health status
- `GET /api/players` - Get all players
- `GET /api/player/{player_id}` - Get player details
- `GET /api/stats/{player_id}` - Get player stats/predictions
- `GET /api/positions` - Get available positions
- `POST /api/predict` - Get predictions for a player

## Features

✨ Beautiful React/Next.js frontend
🎨 Tailwind CSS styling matching design mockups
🔌 REST API backend with FastAPI
📊 Real-time player predictions
🎯 Position filtering
📱 Responsive design

## Production Deployment

### Backend
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend
```bash
npm run build
npm start
```

## Troubleshooting

### "Cannot connect to API"
- Make sure FastAPI is running on http://localhost:8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`

### "Players not loading"
- Check if model file exists at `models/model.pkl`
- Check if data files exist in `Data/archive/`
- View API logs for errors

### Port already in use
- FastAPI: Change port with `--port 8001`
- Next.js: Change port with `npm run dev -- -p 3001`
