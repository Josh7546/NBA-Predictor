import os
from typing import Tuple
import pandas as pd
import numpy as np


def find_column(df_cols, candidates):
    for c in candidates:
        if c in df_cols:
            return c
    return None


def load_players(data_dir: str) -> pd.DataFrame:
    path = os.path.join(data_dir, "Players.csv")
    df = pd.read_csv(path)
    # unify id field
    if 'personId' in df.columns:
        df = df.rename(columns={'personId': 'playerId'})
    return df


def aggregate_player_seasons(data_dir: str, chunksize: int = 200000) -> pd.DataFrame:
    """Read PlayerStatistics.csv in chunks and produce a player-season aggregate dataframe.

    Since data is game-level, we need to extract season from gameDateTimeEst,
    then aggregate by player-season.
    """
    path = os.path.join(data_dir, "PlayerStatistics.csv")
    # actual column names in the CSV
    points_col = "points"
    rebounds_col = "reboundsTotal"
    assists_col = "assists"
    minutes_col = "numMinutes"
    player_id_col = "personId"
    date_col = "gameDateTimeEst"

    agg_list = []
    reader = pd.read_csv(path, chunksize=chunksize, low_memory=False)
    for chunk in reader:
        # extract season from date (assuming YYYY-MM-DD format, season is the year)
        chunk['date'] = pd.to_datetime(chunk[date_col], errors='coerce')
        chunk['season'] = chunk['date'].dt.year
        
        # ensure numeric
        for col in [points_col, rebounds_col, assists_col, minutes_col]:
            chunk[col] = pd.to_numeric(chunk[col], errors='coerce')

        # select and aggregate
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
    # aggregate by season in case there are duplicates
    df_all = df_all.groupby(['playerId', 'season']).agg({
        'pts': 'mean',
        'reb': 'mean',
        'ast': 'mean',
        'mpg': 'mean'
    }).reset_index()
    
    return df_all


def build_feature_table(data_dir: str) -> pd.DataFrame:
    """Builds a feature table by joining players and aggregated player-season stats.

    Output: rows per (playerId, season) with features and targets (pts, reb, ast).
    """
    players = load_players(data_dir)
    stats = aggregate_player_seasons(data_dir)

    if stats.empty:
        raise ValueError("No aggregated stats generated. Check PlayerStatistics.csv")

    print(f"Loaded {len(stats)} player-season records")
    print(f"Players table has {len(players)} players")

    # join player meta
    df = stats.merge(players, left_on='playerId', right_on='playerId', how='left')

    print(f"After merge: {len(df)} records")

    # feature: age approximation (season - birthyear if available)
    if 'birthdate' in df.columns:
        # birthdate often yyyy-mm-dd
        df['birthyear'] = pd.to_datetime(df['birthdate'], errors='coerce').dt.year
        df['age'] = df['season'] - df['birthyear']
        df['age'] = df['age'].fillna(0)

    # Convert position flags to numeric (0/1)
    for pos in ['guard', 'forward', 'center']:
        if pos in df.columns:
            df[pos] = df[pos].apply(lambda x: 1 if str(x).lower() == 'true' else 0)

    # fill missing numeric features
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    df[numeric_cols] = df[numeric_cols].fillna(0)

    # target safety: ensure pts/reb/ast exist
    for t in ['pts', 'reb', 'ast']:
        if t not in df.columns:
            df[t] = 0.0

    # build feature list: season + age + mpg + height/weight if available
    features = ['season', 'mpg']
    if 'age' in df.columns:
        features.append('age')
    
    # include physicals if present
    for c in ['height', 'bodyWeight']:
        if c in df.columns:
            features.append(c)

    # position flags (if present) - these are now numeric 0/1
    for pos in ['guard', 'forward', 'center']:
        if pos in df.columns:
            features.append(pos)

    # ensure all features exist
    features = [f for f in features if f in df.columns]

    # final table - use playerId + features (which includes season) + targets
    # Remove duplicates while preserving order
    all_cols = ['playerId'] + features + ['pts', 'reb', 'ast']
    seen = set()
    unique_cols = []
    for c in all_cols:
        if c not in seen:
            seen.add(c)
            unique_cols.append(c)
    
    out = df[unique_cols].copy()
    
    # drop rows with NaN in targets
    out = out.dropna(subset=['pts', 'reb', 'ast'])
    
    print(f"Final feature table: {out.shape}")
    print(f"Features: {features}")
    
    return out
