"""
🏀 NBAVISION BACKEND v3.1 - Fully Hardened Version
Ensures absolute pathing and full sync with frontend hooks.
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import joblib
import os
import sys
import time
from pathlib import Path

# Absolute Pathing Setup - Forces root awareness
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

try:
    from src.predictor import NBAPredictor
except ImportError:
    class NBAPredictor:
        def __init__(self, models, scaler, features):
            self.models, self.scaler, self.features = models, scaler, features
        def predict(self, X):
            X_sc = self.scaler.transform(X)
            return np.column_stack([self.models[s].predict(X_sc) for s in ['pts', 'reb', 'ast']])

from nba_api.stats.endpoints import playercareerstats

app = FastAPI(title="NBAVISION API", version="3.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = None
model_features = []
players_df = None
player_stats_df = None  # Player statistics for sorting by performance
live_stats_cache = {}
LIVE_STATS_CACHE_DURATION = 3600 

@app.on_event("startup")
async def load_resources():
    global model, model_features, players_df, player_stats_df
    # Robust pathing for model and data
    model_path = BASE_DIR / "models" / "model.pkl"
    csv_path = BASE_DIR / "Data" / "archive" / "Players.csv"
    stats_path = BASE_DIR / "Data" / "archive" / "PlayerStatistics.csv"

    try:
        if model_path.exists():
            m_data = joblib.load(str(model_path))
            model = m_data['model']
            model_features = m_data.get('features', [])
            print(f"✓ Model v3.1 Loaded.")
        else:
            print(f"✗ Model file not found at {model_path}")
    except Exception as e:
        print(f"✗ Model Load Failed: {e}")

    try:
        if csv_path.exists():
            players_df = pd.read_csv(str(csv_path))
            if 'personId' in players_df.columns:
                players_df = players_df.rename(columns={'personId': 'playerId'})
            print(f"✓ {len(players_df)} Players Loaded.")
        else:
            print(f"✗ Players CSV not found at {csv_path}")
    except Exception as e:
        print(f"✗ Players CSV Load Failed: {e}")
    
    # Load player statistics and compute average points per game for sorting
    try:
        if stats_path.exists():
            stats_df = pd.read_csv(str(stats_path))
            # Calculate average points per player
            player_avg = stats_df.groupby('personId').agg({
                'points': 'mean',
                'assists': 'mean', 
                'reboundsTotal': 'mean'
            }).reset_index()
            player_avg.columns = ['playerId', 'avgPts', 'avgAst', 'avgReb']
            player_stats_df = player_avg
            print(f"✓ Player stats aggregated for {len(player_avg)} players.")
        else:
            print(f"✗ PlayerStatistics CSV not found at {stats_path}")
    except Exception as e:
        print(f"✗ PlayerStatistics Load Failed: {e}")

def fetch_live_stats(player_id: int):
    if player_id in live_stats_cache:
        cached = live_stats_cache[player_id]
        if time.time() - cached['timestamp'] < LIVE_STATS_CACHE_DURATION:
            return cached['stats']
    try:
        time.sleep(0.6)
        career = playercareerstats.PlayerCareerStats(player_id=str(player_id))
        df = career.get_data_frames()[0]
        if df.empty: return None
        latest = df.iloc[-1]
        gp = int(latest['GP']) if latest['GP'] > 0 else 0
        if gp == 0: return None
        stats = {
            'pts': round(float(latest['PTS']) / gp, 1),
            'reb': round(float(latest['REB']) / gp, 1),
            'ast': round(float(latest['AST']) / gp, 1),
            'mpg': round(float(latest['MIN']) / gp, 1),
            'games': gp
        }
        live_stats_cache[player_id] = {'stats': stats, 'timestamp': time.time()}
        return stats
    except: return None

@app.get("/api/players")
async def get_players(position: str = Query(None), limit: int = Query(200)):
    global player_stats_df
    if players_df is None:
        raise HTTPException(status_code=503, detail="Players database not loaded")
    df = players_df.copy()
    
    # FILTER FOR CURRENT ERA PLAYERS ONLY
    # Include players with draftYear >= 2010 OR draftYear is empty/NaN (current active stars)
    if "draftYear" in df.columns:
        df["draftYear"] = pd.to_numeric(df["draftYear"], errors="coerce")
        # Keep players with draftYear >= 2010 OR draftYear is NaN (includes current stars like LeBron, Curry, Durant)
        df = df[(df["draftYear"] >= 2010) | (df["draftYear"].isna())]
    
    # Filter by position using the boolean columns (guard, forward, center)
    if position:
        pos = position.lower()
        if pos == "guard" and "guard" in df.columns:
            df = df[df["guard"].astype(str).str.lower() == "true"]
        elif pos == "center" and "center" in df.columns:
            df = df[df["center"].astype(str).str.lower() == "true"]
        elif pos == "forward" and "forward" in df.columns:
            df = df[df["forward"].astype(str).str.lower() == "true"]
    
    # Filter out rows with missing names
    df = df[df["firstName"].notna() & (df["firstName"] != "")]
    df = df[df["lastName"].notna() & (df["lastName"] != "")]
    
    # Join with player stats and sort by average points (stars at top!)
    if player_stats_df is not None:
        df = df.merge(player_stats_df, on='playerId', how='left')
        df['avgPts'] = df['avgPts'].fillna(0)
        df = df.sort_values('avgPts', ascending=False)
    else:
        # Fallback: sort alphabetically
        df = df.sort_values(["lastName", "firstName"])
    
    df = df.head(limit)
    players_list = []
    for _, row in df.iterrows():
        # Determine position string from boolean columns
        pos_str = "Forward"
        if str(row.get("guard", "")).lower() == "true":
            pos_str = "Guard"
        elif str(row.get("center", "")).lower() == "true":
            pos_str = "Center"
        elif str(row.get("forward", "")).lower() == "true":
            pos_str = "Forward"
        
        # Include stats directly in player data (no separate API call needed!)
        avg_pts = float(row.get("avgPts", 0)) if pd.notna(row.get("avgPts")) else 0
        avg_reb = float(row.get("avgReb", 0)) if pd.notna(row.get("avgReb")) else 0
        avg_ast = float(row.get("avgAst", 0)) if pd.notna(row.get("avgAst")) else 0
        
        players_list.append({
            "playerId": int(row["playerId"]),
            "firstName": str(row.get("firstName", "Unknown")),
            "lastName": str(row.get("lastName", "Player")),
            "position": pos_str,
            "teamCity": str(row.get("teamCity", "")),
            "teamName": str(row.get("teamName", "")),
            "imageUrl": f"https://cdn.nba.com/headshots/nba/latest/1040x760/{int(row['playerId'])}.png",
            "stats": {
                "pts": {"current": round(avg_pts, 1), "projected": round(avg_pts * 1.02, 1), "trend": round(avg_pts * 0.02, 1)},
                "reb": {"current": round(avg_reb, 1), "projected": round(avg_reb * 1.01, 1), "trend": round(avg_reb * 0.01, 1)},
                "ast": {"current": round(avg_ast, 1), "projected": round(avg_ast * 1.02, 1), "trend": round(avg_ast * 0.02, 1)}
            }
        })
    return {"total": len(players_list), "players": players_list}

@app.get("/api/player/{player_id}")
async def get_player_detail(player_id: int):
    if players_df is None: raise HTTPException(status_code=503, detail="Database error")
    p = players_df[players_df['playerId'] == player_id]
    if p.empty: raise HTTPException(status_code=404, detail="Player not found")
    row = p.iloc[0]
    return {
        "playerId": int(row["playerId"]),
        "firstName": str(row.get("firstName", "Unknown")),
        "lastName": str(row.get("lastName", "Player")),
        "position": str(row.get("position", "F")),
        "teamCity": str(row.get("teamCity", "")),
        "teamName": str(row.get("teamName", ""))
    }

@app.get("/api/stats/{player_id}")
async def get_player_stats(player_id: int):
    live = fetch_live_stats(player_id)
    if not live: raise HTTPException(status_code=404, detail="Live stats unavailable")
    if model is None: raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        p = players_df[players_df['playerId'] == player_id].iloc[0]
        bd = pd.to_datetime(p.get('birthdate'), errors='coerce')
        age = 2026 - bd.year if pd.notna(bd) else 27
        is_g = 1 if 'guard' in str(p).lower() else 0
        is_c = 1 if 'center' in str(p).lower() else 0
        peak = 27 if is_g else (26.5 if is_c else 27.5)
        diff = age - peak
        f_dict = {
            'curr_pts': live['pts'], 'curr_reb': live['reb'], 'curr_ast': live['ast'],
            'curr_mpg': live['mpg'], 'curr_games': live['games'], 'pts_trend': 0,
            'age': age, 'years_from_peak': diff, 'dist_sq': diff**2,
            'guard': is_g, 'forward': 1 if not (is_g or is_c) else 0,
            'center': is_c, 'is_star': 1 if live['pts'] > 20 else 0
        }
        X = pd.DataFrame([{k: f_dict.get(k, 0) for k in model_features}])
        pred = model.predict(X)[0]
        res = lambda c, p: {"current": round(c, 1), "projected": round(p, 1), "trend": round(((p-c)/c*100), 1) if c>0 else 0}
        return {
            "playerId": player_id,
            "predictions": {"pts": res(live['pts'], pred[0]), "reb": res(live['reb'], pred[1]), "ast": res(live['ast'], pred[2])}
        }
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health():
    return {
        "status": "healthy", 
        "model_loaded": model is not None, 
        "players_loaded": players_df is not None,
        "predictions_cached": 0 # Matches HealthResponse interface
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)