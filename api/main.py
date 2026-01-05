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
matchup_model = None  # Matchup prediction model
live_stats_cache = {}
LIVE_STATS_CACHE_DURATION = 3600 

@app.on_event("startup")
async def load_resources():
    global model, model_features, players_df, player_stats_df, matchup_model
    # Robust pathing for model and data
    model_path = BASE_DIR / "models" / "model.pkl"
    matchup_model_path = BASE_DIR / "models" / "matchup_model.pkl"
    csv_path = BASE_DIR / "Data" / "archive" / "Players.csv"
    stats_path = BASE_DIR / "Data" / "archive" / "PlayerStatistics.csv"

    try:
        if model_path.exists():
            m_data = joblib.load(str(model_path))
            model = m_data['model']
            model_features = m_data.get('features', [])
            print(f"✓ Player Model v3.1 Loaded.")
        else:
            print(f"✗ Player model file not found at {model_path}")
    except Exception as e:
        print(f"✗ Player Model Load Failed: {e}")

    # Load matchup model
    try:
        if matchup_model_path.exists():
            matchup_model = joblib.load(str(matchup_model_path))
            print(f"✓ Matchup Model v1.0 Loaded.")
        else:
            print(f"✗ Matchup model file not found at {matchup_model_path}")
    except Exception as e:
        print(f"✗ Matchup Model Load Failed: {e}")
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
        "matchup_model_loaded": matchup_model is not None,
        "predictions_cached": 0
    }

# ============================================================================
# MATCHUP PREDICTION ENDPOINTS
# ============================================================================

# NBA Team ID mapping
NBA_TEAMS = {
    1610612737: {"id": "ATL", "city": "Atlanta", "name": "Hawks", "conference": "East"},
    1610612738: {"id": "BOS", "city": "Boston", "name": "Celtics", "conference": "East"},
    1610612751: {"id": "BKN", "city": "Brooklyn", "name": "Nets", "conference": "East"},
    1610612766: {"id": "CHA", "city": "Charlotte", "name": "Hornets", "conference": "East"},
    1610612741: {"id": "CHI", "city": "Chicago", "name": "Bulls", "conference": "East"},
    1610612739: {"id": "CLE", "city": "Cleveland", "name": "Cavaliers", "conference": "East"},
    1610612742: {"id": "DAL", "city": "Dallas", "name": "Mavericks", "conference": "West"},
    1610612743: {"id": "DEN", "city": "Denver", "name": "Nuggets", "conference": "West"},
    1610612765: {"id": "DET", "city": "Detroit", "name": "Pistons", "conference": "East"},
    1610612744: {"id": "GSW", "city": "Golden State", "name": "Warriors", "conference": "West"},
    1610612745: {"id": "HOU", "city": "Houston", "name": "Rockets", "conference": "West"},
    1610612754: {"id": "IND", "city": "Indiana", "name": "Pacers", "conference": "East"},
    1610612746: {"id": "LAC", "city": "LA", "name": "Clippers", "conference": "West"},
    1610612747: {"id": "LAL", "city": "Los Angeles", "name": "Lakers", "conference": "West"},
    1610612763: {"id": "MEM", "city": "Memphis", "name": "Grizzlies", "conference": "West"},
    1610612748: {"id": "MIA", "city": "Miami", "name": "Heat", "conference": "East"},
    1610612749: {"id": "MIL", "city": "Milwaukee", "name": "Bucks", "conference": "East"},
    1610612750: {"id": "MIN", "city": "Minnesota", "name": "Timberwolves", "conference": "West"},
    1610612740: {"id": "NOP", "city": "New Orleans", "name": "Pelicans", "conference": "West"},
    1610612752: {"id": "NYK", "city": "New York", "name": "Knicks", "conference": "East"},
    1610612760: {"id": "OKC", "city": "Oklahoma City", "name": "Thunder", "conference": "West"},
    1610612753: {"id": "ORL", "city": "Orlando", "name": "Magic", "conference": "East"},
    1610612755: {"id": "PHI", "city": "Philadelphia", "name": "76ers", "conference": "East"},
    1610612756: {"id": "PHX", "city": "Phoenix", "name": "Suns", "conference": "West"},
    1610612757: {"id": "POR", "city": "Portland", "name": "Trail Blazers", "conference": "West"},
    1610612758: {"id": "SAC", "city": "Sacramento", "name": "Kings", "conference": "West"},
    1610612759: {"id": "SAS", "city": "San Antonio", "name": "Spurs", "conference": "West"},
    1610612761: {"id": "TOR", "city": "Toronto", "name": "Raptors", "conference": "East"},
    1610612762: {"id": "UTA", "city": "Utah", "name": "Jazz", "conference": "West"},
    1610612764: {"id": "WAS", "city": "Washington", "name": "Wizards", "conference": "East"},
}

# Reverse lookup: abbreviation to team ID
TEAM_ABBREV_TO_ID = {v["id"]: k for k, v in NBA_TEAMS.items()}
TEAM_NAME_TO_ID = {f"{v['city']} {v['name']}": k for k, v in NBA_TEAMS.items()}

@app.get("/api/teams")
async def get_teams():
    """Get list of all NBA teams."""
    teams = [
        {
            "id": info["id"],
            "teamId": team_id,
            "name": info["name"],
            "city": info["city"],
            "fullName": f"{info['city']} {info['name']}",
            "conference": info["conference"]
        }
        for team_id, info in NBA_TEAMS.items()
    ]
    teams.sort(key=lambda x: x["fullName"])
    return {"teams": teams}

@app.post("/api/predict-matchup")
async def predict_matchup(home_team: str = Query(...), away_team: str = Query(...)):
    """
    Predict the outcome of a matchup between two teams.
    Teams can be specified by full name (e.g., "Oklahoma City Thunder") or abbreviation (e.g., "OKC").
    """
    if matchup_model is None:
        raise HTTPException(status_code=503, detail="Matchup model not loaded")
    
    # Resolve team IDs
    home_id = TEAM_ABBREV_TO_ID.get(home_team) or TEAM_NAME_TO_ID.get(home_team)
    away_id = TEAM_ABBREV_TO_ID.get(away_team) or TEAM_NAME_TO_ID.get(away_team)
    
    if not home_id:
        raise HTTPException(status_code=400, detail=f"Unknown home team: {home_team}")
    if not away_id:
        raise HTTPException(status_code=400, detail=f"Unknown away team: {away_team}")
    
    try:
        # Get team averages from model
        team_avgs = matchup_model.get('team_averages', {})
        h2h = matchup_model.get('h2h', {})
        scaler = matchup_model['scaler']
        win_model = matchup_model['win_model']
        score_model = matchup_model['score_model']
        
        # Default stats if team not in training data
        default_stats = {
            'off_rating': 110, 'def_rating': 110, 'fg_pct_avg': 0.46,
            'three_pct_avg': 0.36, 'reb_avg': 44, 'ast_avg': 25,
            'tov_avg': 14, 'win_pct_10': 0.5
        }
        
        home_stats = team_avgs.get(home_id, default_stats)
        away_stats = team_avgs.get(away_id, default_stats)
        
        # Build feature vector
        features = {
            'home_off_rating': home_stats.get('off_rating', 110),
            'home_def_rating': home_stats.get('def_rating', 110),
            'home_fg_pct': home_stats.get('fg_pct_avg', 0.46),
            'home_three_pct': home_stats.get('three_pct_avg', 0.36),
            'home_reb': home_stats.get('reb_avg', 44),
            'home_ast': home_stats.get('ast_avg', 25),
            'home_tov': home_stats.get('tov_avg', 14),
            'home_win_pct': home_stats.get('win_pct_10', 0.5),
            'away_off_rating': away_stats.get('off_rating', 110),
            'away_def_rating': away_stats.get('def_rating', 110),
            'away_fg_pct': away_stats.get('fg_pct_avg', 0.46),
            'away_three_pct': away_stats.get('three_pct_avg', 0.36),
            'away_reb': away_stats.get('reb_avg', 44),
            'away_ast': away_stats.get('ast_avg', 25),
            'away_tov': away_stats.get('tov_avg', 14),
            'away_win_pct': away_stats.get('win_pct_10', 0.5),
            'off_diff': home_stats.get('off_rating', 110) - away_stats.get('off_rating', 110),
            'def_diff': away_stats.get('def_rating', 110) - home_stats.get('def_rating', 110),
            'win_pct_diff': home_stats.get('win_pct_10', 0.5) - away_stats.get('win_pct_10', 0.5),
            'h2h_home_rate': h2h.get((home_id, away_id), 0.5)
        }
        
        X = pd.DataFrame([features])
        X_sc = scaler.transform(X)
        
        # Predictions
        home_win_prob = float(win_model.predict_proba(X_sc)[0][1])
        score_diff = float(score_model.predict(X_sc)[0])
        
        # Estimate scores (using average scoring ~110 ppg baseline)
        base_score = 110
        home_score = round(base_score + score_diff / 2)
        away_score = round(base_score - score_diff / 2)
        
        home_info = NBA_TEAMS[home_id]
        away_info = NBA_TEAMS[away_id]
        
        winner = f"{home_info['city']} {home_info['name']}" if home_win_prob > 0.5 else f"{away_info['city']} {away_info['name']}"
        
        return {
            "homeTeam": f"{home_info['city']} {home_info['name']}",
            "awayTeam": f"{away_info['city']} {away_info['name']}",
            "homeScore": home_score,
            "awayScore": away_score,
            "winner": winner,
            "winProbability": round(home_win_prob if home_win_prob > 0.5 else (1 - home_win_prob), 3),
            "homeWinProbability": round(home_win_prob, 3),
            "awayWinProbability": round(1 - home_win_prob, 3),
            "scoreDifferential": round(score_diff, 1),
            "h2hHistoricalRate": round(h2h.get((home_id, away_id), 0.5), 3)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/standings")
async def get_standings():
    """Get current NBA standings - pulls from live data or returns cached."""
    try:
        from nba_api.stats.endpoints import leaguestandings
        standings = leaguestandings.LeagueStandings(season='2025-26')
        df = standings.get_data_frames()[0]
        
        western = []
        eastern = []
        
        for _, row in df.iterrows():
            team_data = {
                "rank": int(row.get('PlayoffRank', row.get('LeagueRank', 0))),
                "team": f"{row['TeamCity']} {row['TeamName']}",
                "wins": int(row['WINS']),
                "losses": int(row['LOSSES']),
                "pct": f"{float(row['WinPCT']):.3f}"
            }
            if row['Conference'] == 'West':
                western.append(team_data)
            else:
                eastern.append(team_data)
        
        western.sort(key=lambda x: x['rank'])
        eastern.sort(key=lambda x: x['rank'])
        
        return {
            "western": western,
            "eastern": eastern,
            "season": "2025-26",
            "source": "NBA.com",
            "last_updated": pd.Timestamp.now().isoformat()
        }
    except Exception as e:
        # Fallback to empty standings
        return {
            "western": [],
            "eastern": [],
            "season": "2025-26",
            "source": "unavailable",
            "error": str(e)
        }

@app.get("/api/recent-games")
async def get_recent_games(limit: int = Query(20, ge=1, le=100)):
    """Get recent games from the current season."""
    try:
        games_path = BASE_DIR / "Data" / "archive" / "Games.csv"
        if not games_path.exists():
            return {"games": [], "error": "Games data not found"}
        
        # Read games and get the most recent ones
        games_df = pd.read_csv(str(games_path))
        
        # Parse the datetime with flexible format (handles timezone offsets)
        games_df['gameDate'] = pd.to_datetime(games_df['gameDateTimeEst'], format='mixed', utc=True)
        games_df = games_df.sort_values('gameDate', ascending=False)
        
        # Get the most recent games
        recent = games_df.head(limit)
        
        games = []
        for _, row in recent.iterrows():
            home_team = f"{row['hometeamCity']} {row['hometeamName']}"
            away_team = f"{row['awayteamCity']} {row['awayteamName']}"
            home_score = int(row['homeScore']) if pd.notna(row['homeScore']) else 0
            away_score = int(row['awayScore']) if pd.notna(row['awayScore']) else 0
            winner_id = row['winner']
            
            # Determine winner by comparing IDs
            if winner_id == row['hometeamId']:
                winner = home_team
            else:
                winner = away_team
            
            games.append({
                "id": int(row['gameId']),
                "date": row['gameDate'].strftime('%b %d, %Y'),
                "homeTeam": home_team,
                "awayTeam": away_team,
                "homeScore": home_score,
                "awayScore": away_score,
                "winner": winner
            })
        
        return {"games": games, "total": len(games)}
    except Exception as e:
        return {"games": [], "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)