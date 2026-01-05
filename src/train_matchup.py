"""
🏀 NBA MATCHUP PREDICTION MODEL v1.0

This model predicts the winner and score differential between two NBA teams.

Features used:
1. Team offensive/defensive ratings (rolling averages)
2. Head-to-head historical performance
3. Home court advantage
4. Current roster strength (aggregated player stats)
5. Recent form (last 10 games win %)

Output:
- Win probability for home team
- Predicted score differential
"""

import os
import argparse
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_absolute_error, roc_auc_score


def load_games(data_dir: str) -> pd.DataFrame:
    """Load and prepare games data."""
    print("=" * 70)
    print("🏀 NBA MATCHUP PREDICTION MODEL v1.0")
    print("=" * 70)
    
    games = pd.read_csv(os.path.join(data_dir, "Games.csv"))
    games['date'] = pd.to_datetime(games['gameDateTimeEst'], errors='coerce')
    games['season'] = games['date'].dt.year
    games = games[games['season'] >= 2015]  # Use recent data
    games = games.dropna(subset=['homeScore', 'awayScore', 'winner'])
    
    # Create target: 1 if home team wins, 0 if away wins
    games['home_win'] = (games['winner'] == games['hometeamId']).astype(int)
    games['score_diff'] = games['homeScore'] - games['awayScore']
    
    print(f"✓ Loaded {len(games)} games from {games['season'].min()} to {games['season'].max()}")
    return games


def load_team_stats(data_dir: str) -> pd.DataFrame:
    """Load and aggregate team statistics."""
    print("Loading team statistics...")
    
    chunks = []
    for chunk in pd.read_csv(os.path.join(data_dir, "TeamStatistics.csv"), chunksize=50000):
        chunk['date'] = pd.to_datetime(chunk['gameDateTimeEst'], errors='coerce')
        chunk['season'] = chunk['date'].dt.year
        chunk = chunk[chunk['season'] >= 2015]
        
        if chunk.empty:
            continue
            
        # Select relevant columns
        cols = ['gameId', 'teamId', 'opponentTeamId', 'home', 'win', 'teamScore', 'opponentScore',
                'assists', 'blocks', 'steals', 'fieldGoalsPercentage', 'threePointersPercentage',
                'freeThrowsPercentage', 'reboundsTotal', 'turnovers', 'date', 'season']
        chunk = chunk[[c for c in cols if c in chunk.columns]]
        chunks.append(chunk)
    
    team_stats = pd.concat(chunks, ignore_index=True)
    print(f"✓ Loaded {len(team_stats)} team game records")
    return team_stats


def load_player_rosters(data_dir: str) -> pd.DataFrame:
    """Load player statistics and aggregate by team for roster strength."""
    print("Loading player rosters...")
    
    chunks = []
    for chunk in pd.read_csv(os.path.join(data_dir, "PlayerStatistics.csv"), chunksize=100000, low_memory=False):
        chunk['date'] = pd.to_datetime(chunk['gameDateTimeEst'], errors='coerce')
        chunk['season'] = chunk['date'].dt.year
        chunk = chunk[chunk['season'] >= 2020]  # Recent rosters
        
        if chunk.empty:
            continue
        
        # Get team city + name to identify team
        if 'playerteamCity' in chunk.columns and 'playerteamName' in chunk.columns:
            chunk['team_full'] = chunk['playerteamCity'] + ' ' + chunk['playerteamName']
        
        # Aggregate player stats by team per season
        team_cols = ['team_full', 'season']
        if 'team_full' in chunk.columns:
            agg = chunk.groupby(team_cols).agg({
                'points': 'mean',
                'assists': 'mean',
                'reboundsTotal': 'mean'
            }).reset_index()
            agg.columns = ['team_full', 'season', 'roster_ppg', 'roster_apg', 'roster_rpg']
            chunks.append(agg)
    
    if chunks:
        rosters = pd.concat(chunks).groupby(['team_full', 'season']).mean().reset_index()
        print(f"✓ Aggregated roster data for {rosters['team_full'].nunique()} teams")
        return rosters
    return pd.DataFrame()


def compute_team_features(team_stats: pd.DataFrame) -> pd.DataFrame:
    """Compute rolling averages and team features."""
    print("Computing team features...")
    
    team_stats = team_stats.sort_values(['teamId', 'date'])
    
    # Rolling averages (last 10 games)
    features = []
    for team_id, group in team_stats.groupby('teamId'):
        group = group.sort_values('date')
        
        # Rolling stats
        group['off_rating'] = group['teamScore'].rolling(10, min_periods=3).mean()
        group['def_rating'] = group['opponentScore'].rolling(10, min_periods=3).mean()
        group['fg_pct_avg'] = group['fieldGoalsPercentage'].rolling(10, min_periods=3).mean()
        group['three_pct_avg'] = group['threePointersPercentage'].rolling(10, min_periods=3).mean()
        group['reb_avg'] = group['reboundsTotal'].rolling(10, min_periods=3).mean()
        group['ast_avg'] = group['assists'].rolling(10, min_periods=3).mean()
        group['tov_avg'] = group['turnovers'].rolling(10, min_periods=3).mean()
        group['win_pct_10'] = group['win'].rolling(10, min_periods=3).mean()
        
        features.append(group)
    
    result = pd.concat(features, ignore_index=True)
    print(f"✓ Computed features for {result['teamId'].nunique()} teams")
    return result


def compute_head_to_head(games: pd.DataFrame) -> dict:
    """Compute head-to-head win rates between team pairs."""
    print("Computing head-to-head history...")
    
    h2h = {}
    for _, game in games.iterrows():
        home_id = game['hometeamId']
        away_id = game['awayteamId']
        home_win = game['home_win']
        
        key = (home_id, away_id)
        if key not in h2h:
            h2h[key] = {'wins': 0, 'games': 0}
        h2h[key]['games'] += 1
        h2h[key]['wins'] += home_win
    
    # Convert to win rate
    for key in h2h:
        h2h[key] = h2h[key]['wins'] / h2h[key]['games'] if h2h[key]['games'] > 0 else 0.5
    
    print(f"✓ Computed {len(h2h)} head-to-head matchup rates")
    return h2h


def build_training_data(games: pd.DataFrame, team_features: pd.DataFrame, h2h: dict) -> pd.DataFrame:
    """Build feature matrix for training."""
    print("\nBuilding training dataset...")
    
    # Create lookup for team features by gameId and teamId
    team_lookup = team_features.set_index(['gameId', 'teamId']).to_dict('index')
    
    rows = []
    for _, game in games.iterrows():
        home_id = game['hometeamId']
        away_id = game['awayteamId']
        game_id = game['gameId']
        
        # Get team features
        home_key = (game_id, home_id)
        away_key = (game_id, away_id)
        
        if home_key not in team_lookup or away_key not in team_lookup:
            continue
        
        home = team_lookup[home_key]
        away = team_lookup[away_key]
        
        # Skip if missing rolling stats
        if pd.isna(home.get('off_rating')) or pd.isna(away.get('off_rating')):
            continue
        
        # Head to head
        h2h_rate = h2h.get((home_id, away_id), 0.5)
        
        rows.append({
            # Home team features
            'home_off_rating': home.get('off_rating', 100),
            'home_def_rating': home.get('def_rating', 100),
            'home_fg_pct': home.get('fg_pct_avg', 0.45),
            'home_three_pct': home.get('three_pct_avg', 0.35),
            'home_reb': home.get('reb_avg', 40),
            'home_ast': home.get('ast_avg', 25),
            'home_tov': home.get('tov_avg', 14),
            'home_win_pct': home.get('win_pct_10', 0.5),
            
            # Away team features
            'away_off_rating': away.get('off_rating', 100),
            'away_def_rating': away.get('def_rating', 100),
            'away_fg_pct': away.get('fg_pct_avg', 0.45),
            'away_three_pct': away.get('three_pct_avg', 0.35),
            'away_reb': away.get('reb_avg', 40),
            'away_ast': away.get('ast_avg', 25),
            'away_tov': away.get('tov_avg', 14),
            'away_win_pct': away.get('win_pct_10', 0.5),
            
            # Differential features
            'off_diff': home.get('off_rating', 100) - away.get('off_rating', 100),
            'def_diff': away.get('def_rating', 100) - home.get('def_rating', 100),  # Lower is better
            'win_pct_diff': home.get('win_pct_10', 0.5) - away.get('win_pct_10', 0.5),
            
            # Head to head
            'h2h_home_rate': h2h_rate,
            
            # Targets
            'home_win': game['home_win'],
            'score_diff': game['score_diff']
        })
    
    df = pd.DataFrame(rows)
    print(f"✓ Built {len(df)} training samples")
    return df


def train_matchup_model(data_dir: str, out_dir: str):
    """Main training function."""
    # Load data
    games = load_games(data_dir)
    team_stats = load_team_stats(data_dir)
    h2h = compute_head_to_head(games)
    
    # Compute features
    team_features = compute_team_features(team_stats)
    
    # Build training data
    train_df = build_training_data(games, team_features, h2h)
    
    if len(train_df) < 100:
        raise ValueError("Not enough training data. Check your CSV files.")
    
    # Features
    feature_cols = [
        'home_off_rating', 'home_def_rating', 'home_fg_pct', 'home_three_pct',
        'home_reb', 'home_ast', 'home_tov', 'home_win_pct',
        'away_off_rating', 'away_def_rating', 'away_fg_pct', 'away_three_pct',
        'away_reb', 'away_ast', 'away_tov', 'away_win_pct',
        'off_diff', 'def_diff', 'win_pct_diff', 'h2h_home_rate'
    ]
    
    X = train_df[feature_cols].fillna(0)
    y_win = train_df['home_win']
    y_score = train_df['score_diff']
    
    X_train, X_test, y_win_train, y_win_test, y_score_train, y_score_test = train_test_split(
        X, y_win, y_score, test_size=0.2, random_state=42
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc = scaler.transform(X_test)
    
    # Train win probability classifier
    print("\nTraining win probability model...")
    win_model = GradientBoostingClassifier(
        n_estimators=200, learning_rate=0.05, max_depth=4,
        subsample=0.8, random_state=42
    )
    win_model.fit(X_train_sc, y_win_train)
    
    win_preds = win_model.predict(X_test_sc)
    win_proba = win_model.predict_proba(X_test_sc)[:, 1]
    print(f"  Accuracy: {accuracy_score(y_win_test, win_preds):.3f}")
    print(f"  ROC AUC: {roc_auc_score(y_win_test, win_proba):.3f}")
    
    # Train score differential regressor
    print("\nTraining score differential model...")
    score_model = GradientBoostingRegressor(
        n_estimators=200, learning_rate=0.05, max_depth=4,
        loss='huber', subsample=0.8, random_state=42
    )
    score_model.fit(X_train_sc, y_score_train)
    
    score_preds = score_model.predict(X_test_sc)
    print(f"  MAE: {mean_absolute_error(y_score_test, score_preds):.2f} points")
    
    # Compute team averages for inference (latest stats per team)
    print("\nComputing team averages for inference...")
    latest_team_stats = team_features.sort_values('date').groupby('teamId').last().reset_index()
    team_averages = latest_team_stats[['teamId', 'off_rating', 'def_rating', 'fg_pct_avg',
                                        'three_pct_avg', 'reb_avg', 'ast_avg', 'tov_avg', 'win_pct_10']]
    team_averages = team_averages.set_index('teamId').to_dict('index')
    
    # Save model
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    model_data = {
        'win_model': win_model,
        'score_model': score_model,
        'scaler': scaler,
        'features': feature_cols,
        'h2h': h2h,
        'team_averages': team_averages
    }
    
    out_path = os.path.join(out_dir, "matchup_model.pkl")
    joblib.dump(model_data, out_path)
    print(f"\n✓ Matchup model saved to {out_path}")
    
    return model_data


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default='Data/archive', help='Path to CSV folder')
    parser.add_argument('--out-dir', default='models', help='Where to save model')
    args = parser.parse_args()
    
    train_matchup_model(args.data_dir, args.out_dir)
