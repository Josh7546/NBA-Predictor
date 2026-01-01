import os
import argparse
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

from src.data_pipeline import build_feature_table


def train(data_dir: str, out_dir: str):
    print(f"Loading data from {data_dir}...")
    df = build_feature_table(data_dir)
    if df.empty:
        raise RuntimeError("No data produced by pipeline. Check CSV files in data dir.")

    # features: all numeric except playerId, season (season kept as feature)
    X = df.drop(columns=['playerId', 'pts', 'reb', 'ast'])
    y = df[['pts', 'reb', 'ast']]

    # simple numeric-only policy
    X = X.select_dtypes(include=[np.number]).fillna(0)

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.15, random_state=42)

    # model
    base = RandomForestRegressor(n_estimators=100, n_jobs=-1, random_state=42)
    model = MultiOutputRegressor(base)
    print("Training model (this may take a while)...")
    model.fit(X_train, y_train)

    preds = model.predict(X_val)
    mse = mean_squared_error(y_val, preds)
    print(f"Validation MSE (multi-target): {mse:.4f}")

    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out_path = os.path.join(out_dir, "model.pkl")
    joblib.dump({'model': model, 'features': X.columns.tolist()}, out_path)
    print(f"Saved model to {out_path}")


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', default='Data/archive', help='Path to CSV folder')
    p.add_argument('--out-dir', default='models', help='Where to save model')
    args = p.parse_args()
    train(args.data_dir, args.out_dir)
