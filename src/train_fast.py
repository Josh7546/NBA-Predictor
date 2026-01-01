"""
Fast baseline model evaluation - minimal dependencies, lightweight model.
"""
import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split
import joblib

from src.data_pipeline import build_feature_table


print("\n" + "="*80)
print("BASELINE MODEL TRAINING")
print("="*80)

print("\n[1/5] Loading data...")
df = build_feature_table("Data/archive")

print(f"[2/5] Preparing features...")
X = df.drop(columns=['playerId', 'pts', 'reb', 'ast'])
y = df[['pts', 'reb', 'ast']]
X = X.select_dtypes(include=['float64', 'int64', 'int32']).fillna(0)

print(f"  Features shape: {X.shape}")
print(f"  Target shape: {y.shape}")

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"  Train: {X_train.shape[0]}, Test: {X_test.shape[0]}")

print(f"\n[3/5] Training model (20 trees, max_depth=12)...")
base = RandomForestRegressor(n_estimators=20, max_depth=12, n_jobs=-1, random_state=42)
model = MultiOutputRegressor(base)
model.fit(X_train, y_train)
print("✓ Training complete")

print(f"\n[4/5] Evaluating predictions...")
y_pred_train = model.predict(X_train)
y_pred_test = model.predict(X_test)

targets = ['pts', 'reb', 'ast']
print("\n" + "="*80)
print("RESULTS - Per-Target Performance")
print("="*80)

for i, target in enumerate(targets):
    y_true_test = y_test.iloc[:, i].values
    y_pred_test_target = y_pred_test[:, i]
    y_true_train = y_train.iloc[:, i].values
    y_pred_train_target = y_pred_train[:, i]
    
    rmse_train = (mean_squared_error(y_true_train, y_pred_train_target)) ** 0.5
    mae_train = mean_absolute_error(y_true_train, y_pred_train_target)
    r2_train = r2_score(y_true_train, y_pred_train_target)
    
    rmse_test = (mean_squared_error(y_true_test, y_pred_test_target)) ** 0.5
    mae_test = mean_absolute_error(y_true_test, y_pred_test_target)
    r2_test = r2_score(y_true_test, y_pred_test_target)
    
    print(f"\n{target.upper()}:")
    print(f"  TRAIN -> RMSE: {rmse_train:7.4f} | MAE: {mae_train:7.4f} | R²: {r2_train:7.4f}")
    print(f"  TEST  -> RMSE: {rmse_test:7.4f} | MAE: {mae_test:7.4f} | R²: {r2_test:7.4f}")

print(f"\n[5/5] Saving model...")
joblib.dump({
    'model': model,
    'features': X.columns.tolist()
}, 'models/model.pkl')
print("✓ Model saved to models/model.pkl")

print("\n" + "="*80)
print("TRAINING COMPLETE - Model is ready!")
print("="*80)
