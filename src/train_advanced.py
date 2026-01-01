"""
🏀 NBAVISION: ADVANCED PREDICTION ENGINE v3.1

UPGRADES IN v3.1:
1. Non-Linear Age Decay: Uses squared distance from peak to model rapid veteran decline.
2. Huber Loss Function: Robust training that ignores "outlier" injury seasons.
3. Feature Scaling Persistence: Scaler is now bundled into model.pkl to prevent math mismatches.
4. Position-Specific Curves: Refined peak offsets for Guards (27), Centers (26.5), and Forwards (27.5).

KEY INSIGHT: We train on (Season N data) → (Season N+1 stats).
The model learns year-over-year progression/regression patterns.
"""

import os
import argparse
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# Ensure the shared predictor class is available
try:
    from src.predictor import NBAPredictor
except ImportError:
    # Fallback if class is moved
    class NBAPredictor:
        def __init__(self, models, scaler, features):
            self.models = models
            self.scaler = scaler
            self.features = features
        def predict(self, X):
            X_sc = self.scaler.transform(X)
            return np.column_stack([self.models[s].predict(X_sc) for s in ['pts', 'reb', 'ast']])

warnings.filterwarnings('ignore')

def load_data(data_dir: str) -> pd.DataFrame:
    print("=" * 70)
    print("🏀 NBAVISION: ADVANCED PREDICTION ENGINE v3.1")
    print("=" * 70)
    
    players = pd.read_csv(os.path.join(data_dir, "Players.csv"))
    players = players.rename(columns={'personId': 'playerId'}) if 'personId' in players.columns else players
    
    print("Processing statistics...")
    chunks = []
    for chunk in pd.read_csv(os.path.join(data_dir, "PlayerStatistics.csv"), chunksize=100000):
        chunk['date'] = pd.to_datetime(chunk['gameDateTimeEst'], errors='coerce')
        chunk['season'] = chunk['date'].dt.year
        chunk = chunk[chunk['season'] >= 2010]
        
        if chunk.empty: continue
            
        agg = chunk.groupby(['personId', 'season']).agg({
            'points': 'mean', 'reboundsTotal': 'mean', 'assists': 'mean',
            'numMinutes': 'mean', 'gameId': 'nunique'
        }).reset_index()
        agg.columns = ['playerId', 'season', 'pts', 'reb', 'ast', 'mpg', 'games']
        chunks.append(agg)
    
    stats = pd.concat(chunks).groupby(['playerId', 'season']).mean().reset_index()
    stats = stats[stats['games'] >= 15]
    
    df = stats.merge(players, on='playerId', how='left')
    df['birthyear'] = pd.to_datetime(df['birthdate'], errors='coerce').dt.year
    df['age'] = df['season'] - df['birthyear']
    df['age'] = df['age'].clip(19, 45).fillna(27)
    
    for pos in ['guard', 'forward', 'center']:
        df[pos] = df[pos].apply(lambda x: 1 if str(x).lower() == 'true' else 0)
        
    return df

def create_training_data(df: pd.DataFrame) -> pd.DataFrame:
    print("\nEngineering features & target pairs...")
    df = df.sort_values(['playerId', 'season'])
    rows = []
    
    for pid, player in df.groupby('playerId'):
        if len(player) < 2: continue
        
        for i in range(len(player) - 1):
            curr, nxt = player.iloc[i], player.iloc[i+1]
            if nxt['season'] - curr['season'] > 2: continue
            
            # Trajectory Calculation
            history = player.iloc[:i]
            pts_trend = curr['pts'] - history['pts'].tail(2).mean() if not history.empty else 0
            
            # Position-Specific Age Curve
            peak = 27 if curr['guard'] else (26.5 if curr['center'] else 27.5)
            dist_from_peak = curr['age'] - peak
            
            rows.append({
                'curr_pts': curr['pts'], 'curr_reb': curr['reb'], 'curr_ast': curr['ast'],
                'curr_mpg': curr['mpg'], 'curr_games': curr['games'],
                'pts_trend': pts_trend, 'age': curr['age'],
                'years_from_peak': dist_from_peak,
                'dist_sq': dist_from_peak ** 2, # Non-linear decline
                'guard': curr['guard'], 'forward': curr.get('forward', 0), 'center': curr['center'],
                'is_star': 1 if curr['pts'] > 20 else 0,
                'next_pts': nxt['pts'], 'next_reb': nxt['reb'], 'next_ast': nxt['ast']
            })
            
    return pd.DataFrame(rows)

def train_models(data_dir: str, out_dir: str):
    df = load_data(data_dir)
    train_df = create_training_data(df)
    
    features = [
        'curr_pts', 'curr_reb', 'curr_ast', 'curr_mpg', 'curr_games',
        'pts_trend', 'age', 'years_from_peak', 'dist_sq',
        'guard', 'forward', 'center', 'is_star'
    ]
    
    X = train_df[features].fillna(0)
    y = train_df[['next_pts', 'next_reb', 'next_ast']]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc = scaler.transform(X_test)
    
    models = {}
    for stat in ['pts', 'reb', 'ast']:
        print(f"Training {stat.upper()} model...")
        model = GradientBoostingRegressor(
            n_estimators=400, learning_rate=0.04, max_depth=4, 
            loss='huber', subsample=0.8, random_state=42
        )
        model.fit(X_train_sc, y_train[f'next_{stat}'])
        models[stat] = model
        
        preds = model.predict(X_test_sc)
        print(f" > MAE: {mean_absolute_error(y_test[f'next_{stat}'], preds):.2f} | R²: {r2_score(y_test[f'next_{stat}'], preds):.2f}")

    predictor = NBAPredictor(models, scaler, features)
    
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    joblib.dump({'model': predictor, 'scaler': scaler, 'features': features}, os.path.join(out_dir, "model.pkl"))
    print(f"\n✓ Model and Scaler exported to {out_dir}/model.pkl")

if __name__ == '__main__':
    train_models('Data/archive', 'models')