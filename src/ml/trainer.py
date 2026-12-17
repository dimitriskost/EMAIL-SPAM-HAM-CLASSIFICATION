
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.metrics import f1_score
import numpy as np
from src.ml.load_data import build_preprocessor


def model(X, y):
    # Fix: Cast labels to int and fit preprocessor + classifier inside a Pipeline per fold
    # so validation-fold statistics never leak into scaling, imputation, or encoding
    y = y.astype(int)
    cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)

    acc_scores = []
    f1_scores = []

    for train_idx, val_idx in cv.split(X, y):
        pipe = Pipeline([
            ('preprocessor', build_preprocessor(X.shape[1])),
            ('clf', RandomForestClassifier(n_estimators=300, random_state=42)),
        ])
        pipe.fit(X[train_idx], y[train_idx])
        y_val_pred = pipe.predict(X[val_idx])
        acc_scores.append(float((y_val_pred == y[val_idx]).mean()))
        f1_scores.append(float(f1_score(y[val_idx], y_val_pred)))

    return acc_scores, f1_scores


if __name__ == "__main__":
    from src.config import NUMERICAL_DATA

    # Fix: Pass raw X_train directly into CV instead of pre-transforming with a globally fitted loader.joblib
    X_train = np.load(NUMERICAL_DATA / "X_train.npy")
    y_train = np.load(NUMERICAL_DATA / "y_train.npy")
    acc_scores, f1_scores = model(X_train, y_train)
    print(f"CV Accuracy per fold: {[round(s, 4) for s in acc_scores]} | Mean: {np.mean(acc_scores):.4f} (+/- {np.std(acc_scores):.4f})")
    print(f"CV F1 (spam) per fold: {[round(s, 4) for s in f1_scores]} | Mean: {np.mean(f1_scores):.4f} (+/- {np.std(f1_scores):.4f})")