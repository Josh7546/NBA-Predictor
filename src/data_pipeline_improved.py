"""
Improved data pipeline with lagged features (previous season stats).
"""
import os
import pandas as pd
import numpy as np


def load_players(data_dir: str) -> pd.DataFrame:
    path = os.path.join(data_dir, "Players.csv")
    df = pd.read_csv(path)
    if 'personId' in df.columns:
        df = df.rename(columns={'personId': 'playerId'})
    return df


def aggregate_player_seasons(data_dir: str, chunksize: int = 200000) -> pd.DataFrame:
    """Read PlayerStatistics.csv and produce player-season aggregate dataframe."""
    path = os.path.join(data_dir, "PlayerStatistics.csv")
    
    points_col = "points"
    rebounds_col = "reboundsTotal"
    assists_col = "assists"
    minutes_col = "numMinutes"
    player_id_col = "personId"
    date_col = "gameDateTimeEst"

    agg_list = []
    reader = pd.read_csv(path, chunksize=chunksize, low_memory=False)
    for chunk in reader:
        chunk['date'] = pd.to_datetime(chunk[date_col], errors='coerce')
        chunk['season'] = chunk['date'].dt.year
        
        for col in [points_col, rebounds_col, assists_col, minutes_col]:
            chunk[col] = pd.to_numeric(chunk[col], errors='coerce')

        small = chunk[[player_id_col, 'season', points_col, rebounds_col, assists_col, minutes_col]].copy()
        small = small.dropna(subset=[player_id_col, 'season'])

        grouped = small.groupby([player_id_col, 'season']).agg({
            points_col: 'mean',
            rebounds_col: 'mean',
            assists_col: 'mean',
            minutes_col: 'mean'
        }).reset_index()
        
        grouped = grouped.rename(columns={
            points_col: 'pts',
            rebounds_col: 'reb',
            assists_col: 'ast',
            minutes_col: 'mpg',
            player_id_col: 'playerId'
        })
        
        agg_list.append(grouped)

    if not agg_list:
        return pd.DataFrame()
    
    df_all = pd.concat(agg_list, ignore_index=True)
    df_all = df_all.groupby(['playerId', 'season']).agg({
        'pts': 'mean',
        'reb': 'mean',
        'ast': 'mean',
        'mpg': 'mean'
    }).reset_index()
    
    return df_all


def build_feature_table_with_lagged(data_dir: str) -> pd.DataFrame:
    """Builds feature table with lagged features (previous season stats)."""
    players = load_players(data_dir)
    stats = aggregate_player_seasons(data_dir)

    if stats.empty:
        raise ValueError("No aggregated stats generated.")

    print(f"Loaded {len(stats)} player-season records")

    # join player meta
    df = stats.merge(players, left_on='playerId', right_on='playerId', how='left')

    # age approximation
    if 'birthdate' in df.columns:
        df['birthyear'] = pd.to_datetime(df['birthdate'], errors='coerce').dt.year
        df['age'] = df['season'] - df['birthyear']
        df['age'] = df['age'].fillna(0)

    # fill missing numeric features
    numeric_cols = df.select_dtypes(include=['float64', 'int64', 'int32']).columns.tolist()
    df[numeric_cols] = df[numeric_cols].fillna(0)

    # ensure targets exist
    for t in ['pts', 'reb', 'ast']:
        if t not in df.columns:
            df[t] = 0.0

    # LAGGED FEATURES: Previous season stats for each player
    print("Creating lagged features (previous season stats)...")
    df = df.sort_values(['playerId', 'season']).reset_index(drop=True)
    
    for stat in ['pts', 'reb', 'ast', 'mpg']:
        df[f'{stat}_lag1'] = df.groupby('playerId')[stat].shift(1)
        df[f'{stat}_lag2'] = df.groupby('playerId')[stat].shift(2)
    
    # Fill NaN lagged features with 0 (first seasons have no lag)
    lag_cols = [col for col in df.columns if 'lag' in col]
    df[lag_cols] = df[lag_cols].fillna(0)

    # Feature set: static features + lagged features
    features = ['season', 'mpg', 'age']
    if 'height' in df.columns:
        features.append('height')
    if 'bodyWeight' in df.columns:
        features.append('bodyWeight')
    
    for pos in ['guard', 'forward', 'center']:
        if pos in df.columns:
            features.append(pos)
    
    # Add lagged features
    features.extend(lag_cols)
    
    # Ensure all features exist
    features = [f for f in features if f in df.columns]

    # Final table
    out = df[['playerId', 'season'] + features + ['pts', 'reb', 'ast']].copy()
    
    # Drop rows with NaN targets
    out = out.dropna(subset=['pts', 'reb', 'ast'])
    
    print(f"Final feature table: {out.shape}")
    print(f"Features ({len(features)}): {features}")
    
    return out
