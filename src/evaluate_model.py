"""
Comprehensive model evaluation and improvement script.
"""
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split
import joblib

from src.data_pipeline import build_feature_table


def evaluate_baseline():
    """Evaluate current baseline RandomForest model."""
    print("\n" + "="*80)
    print("BASELINE MODEL EVALUATION")
    print("="*80)
    
    # Load data
    print("\nLoading data...")
    df = build_feature_table("Data/archive")
    print(f"Total samples: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"\nData shape: {df.shape}")
    print(f"Missing values:\n{df.isnull().sum()}")
    
    # Features and targets
    X = df.drop(columns=['playerId', 'pts', 'reb', 'ast'])
    y = df[['pts', 'reb', 'ast']]
    X = X.select_dtypes(include=[np.number]).fillna(0)
    
    print(f"\nFeature matrix shape: {X.shape}")
    print(f"Features: {X.columns.tolist()}")
    print(f"Target variables: {y.columns.tolist()}")
    
    # Statistics on targets
    print(f"\n" + "-"*80)
    print("TARGET STATISTICS")
    print("-"*80)
    for col in y.columns:
        print(f"\n{col.upper()}:")
        print(f"  Mean: {y[col].mean():.4f}")
        print(f"  Median: {y[col].median():.4f}")
        print(f"  Std: {y[col].std():.4f}")
        print(f"  Min: {y[col].min():.4f}")
        print(f"  Max: {y[col].max():.4f}")
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"\nTrain set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    # Train baseline
    print("\nTraining baseline RandomForest (50 trees, max_depth=20)...")
    base = RandomForestRegressor(n_estimators=50, n_jobs=-1, random_state=42, max_depth=20)
    model = MultiOutputRegressor(base)
    model.fit(X_train, y_train)
    print("✓ Training complete")
    
    # Predict
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    # Evaluate per target
    print("\n" + "-"*80)
    print("PER-TARGET METRICS")
    print("-"*80)
    
    targets = ['pts', 'reb', 'ast']
    metrics = {}
    
    for i, target in enumerate(targets):
        y_true_test = y_test.iloc[:, i].values
        y_pred_test_target = y_pred_test[:, i]
        y_true_train = y_train.iloc[:, i].values
        y_pred_train_target = y_pred_train[:, i]
        
        mse_train = mean_squared_error(y_true_train, y_pred_train_target)
        rmse_train = np.sqrt(mse_train)
        mae_train = mean_absolute_error(y_true_train, y_pred_train_target)
        r2_train = r2_score(y_true_train, y_pred_train_target)
        
        mse_test = mean_squared_error(y_true_test, y_pred_test_target)
        rmse_test = np.sqrt(mse_test)
        mae_test = mean_absolute_error(y_true_test, y_pred_test_target)
        r2_test = r2_score(y_true_test, y_pred_test_target)
        
        metrics[target] = {
            'train_mse': mse_train, 'train_rmse': rmse_train, 'train_mae': mae_train, 'train_r2': r2_train,
            'test_mse': mse_test, 'test_rmse': rmse_test, 'test_mae': mae_test, 'test_r2': r2_test
        }
        
        print(f"\n{target.upper()}:")
        print(f"  Train - RMSE: {rmse_train:.4f}, MAE: {mae_train:.4f}, R²: {r2_train:.4f}")
        print(f"  Test  - RMSE: {rmse_test:.4f}, MAE: {mae_test:.4f}, R²: {r2_test:.4f}")
    
    # Save model
    joblib.dump({
        'model': model,
        'features': X.columns.tolist(),
        'metrics': metrics
    }, 'models/model.pkl')
    print("\n✓ Model saved to models/model.pkl")
    
    return X, y, X_train, X_test, y_train, y_test, model, metrics


def analyze_predictions(X_test, y_test, model):
    """Analyze prediction errors to identify weaknesses."""
    print("\n" + "="*80)
    print("PREDICTION ERROR ANALYSIS")
    print("="*80)
    
    y_pred = model.predict(X_test)
    
    targets = ['pts', 'reb', 'ast']
    
    for i, target in enumerate(targets):
        y_true_target = y_test.iloc[:, i].values
        y_pred_target = y_pred[:, i]
        
        errors = np.abs(y_true_target - y_pred_target)
        pct_errors = (errors / (np.abs(y_true_target) + 1)) * 100
        
        print(f"\n{target.upper()} ERROR DISTRIBUTION:")
        print(f"  Mean error: {errors.mean():.4f}")
        print(f"  Median error: {np.median(errors):.4f}")
        print(f"  Std dev: {errors.std():.4f}")
        print(f"  Max error: {errors.max():.4f} (index {np.argmax(errors)})")
        print(f"  Mean % error: {pct_errors.mean():.2f}%")
        
        # Find worst predictions
        worst_idx = np.argsort(errors)[-5:]
        print(f"\n  Top 5 worst predictions:")
        for idx in worst_idx[::-1]:
            print(f"    True: {y_true_target[idx]:7.2f}, Pred: {y_pred_target[idx]:7.2f}, Error: {errors[idx]:7.2f}")


if __name__ == "__main__":
    X, y, X_train, X_test, y_train, y_test, model, metrics = evaluate_baseline()
    analyze_predictions(X_test, y_test, model)
    
    print("\n" + "="*80)
    print("EVALUATION COMPLETE")
    print("="*80)

