
from sklearn.model_selection import train_test_split
import numpy as np
from src.config import NUMERICAL_DATA


# Fix: Wrap script execution in __main__ guard and use explicit .npy filenames
if __name__ == "__main__":
    x_clean_path = NUMERICAL_DATA / "X_clean.npy"
    y_clean_path = NUMERICAL_DATA / "y_clean.npy"

    X = np.load(x_clean_path)
    y = np.load(y_clean_path)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        stratify=y,
        random_state=42,
        shuffle=True
    )

    np.save(NUMERICAL_DATA / "X_train.npy", X_train)
    np.save(NUMERICAL_DATA / "y_train.npy", y_train)
    np.save(NUMERICAL_DATA / "X_test.npy", X_test)
    np.save(NUMERICAL_DATA / "y_test.npy", y_test)