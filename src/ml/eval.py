
from src.config import NUMERICAL_DATA, MODELS
from src.ml.load_data import load_data
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, accuracy_score, classification_report
import joblib
import numpy as np


# Fix: Wrap script execution in __main__ guard and ensure MODELS directory exists before saving
if __name__ == "__main__":
    # Load datasets
    X_train = np.load(NUMERICAL_DATA / "X_train.npy")
    y_train = np.load(NUMERICAL_DATA / "y_train.npy")
    X_test = np.load(NUMERICAL_DATA / "X_test.npy")
    y_test = np.load(NUMERICAL_DATA / "y_test.npy")

    y_train = y_train.astype(int)
    y_test = y_test.astype(int)

    # Load preprocessor
    preprocessor = joblib.load(MODELS / "loader.joblib")

    # Train
    X_train_loaded = load_data(X_train, preprocessor=preprocessor)
    model = RandomForestClassifier(n_estimators=300, random_state=42)
    model.fit(X_train_loaded, y_train)

    # Eval
    X_test_loaded = load_data(X_test, preprocessor=preprocessor)
    y_pred = model.predict(X_test_loaded)
    acc = accuracy_score(y_test, y_pred)

    print("=" * 66)
    print(f"Final test accuracy: {acc:.4f}")
    print("=" * 66)
    print()
    print(classification_report(y_test, y_pred, digits=3))

    cm = confusion_matrix(y_test, y_pred)
    print("Confusion matrix (rows=true, cols=predicted):")
    print(cm)

    # Save model + predictions
    MODELS.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODELS / "final_model_rf.joblib")
    np.save(NUMERICAL_DATA / "y_test_pred.npy", y_pred)
    print(f"\nModel saved  : {MODELS / 'final_model_rf.joblib'}")
    print(f"Preds saved  : {NUMERICAL_DATA / 'y_test_pred.npy'}")